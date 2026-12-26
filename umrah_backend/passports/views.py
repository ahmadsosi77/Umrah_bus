from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.db.models import Q
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.http import FileResponse
from django.utils import timezone
from PIL import Image, ImageOps, UnidentifiedImageError
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListCreateAPIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from companies.models import AgentMembership
from customers.models import Customer
from travel_requests.models import TravelRequest, TravelRequestCustomer
from .models import Passport, PassportDocument
from .permissions import PassportAccessPermission
from .serializers import AssignPassportSerializer, PassportDocumentSerializer, PassportImageOnlySerializer, PassportSerializer, PassportUploadTooLarge, PassportWriteSerializer, UploadPassportImageSerializer


def _staff_company(user):
    staff = getattr(user, "company_staff", None)
    if staff and staff.is_active and staff.company.is_active: return staff.company
    return None


def _company(user, company_id=None):
    if user.role == "agent":
        if not company_id: raise ValidationError({"company_id": "حدد الشركة المطلوبة."})
        membership = AgentMembership.objects.filter(agent=user, company_id=company_id, status="approved", company__is_active=True).select_related("company").first()
        if not membership: raise NotFound()
        return membership.company
    company = _staff_company(user)
    if not company: raise NotFound()
    if company_id and str(company.pk) != str(company_id): raise NotFound()
    return company


def _passport_queryset(user):
    if user.role == "agent":
        companies = AgentMembership.objects.filter(agent=user, status="approved", company__is_active=True).values("company_id")
        return Passport.objects.filter(company_id__in=companies, customer__agent=user, company__is_active=True)
    company = _staff_company(user)
    return Passport.objects.filter(company=company) if company else Passport.objects.none()


def _clean_image(upload):
    if not upload or upload.size <= 0: raise ValidationError({"image": "الملف فارغ أو غير صالح."})
    if upload.size > settings.MAX_PASSPORT_UPLOAD_BYTES: raise PassportUploadTooLarge()
    extension = Path(upload.name or "").suffix.lower()
    if extension not in {".jpg", ".jpeg", ".png"}: raise ValidationError({"image": "الامتدادات المسموحة هي JPG وPNG فقط."})
    try:
        upload.seek(0)
        with Image.open(upload) as probe:
            image_format = probe.format
            width, height = probe.size
            probe.verify()
        if image_format not in {"JPEG", "PNG"}: raise ValidationError({"image": "الامتدادات المسموحة هي JPG وPNG فقط."})
        if (image_format == "PNG") != (extension == ".png"):
            raise ValidationError({"image": "امتداد الملف لا يطابق محتوى الصورة."})
        expected_type = "image/png" if image_format == "PNG" else "image/jpeg"
        declared_type = getattr(upload, "content_type", None)
        if declared_type not in {None, "application/octet-stream", expected_type}:
            raise ValidationError({"image": "نوع الملف لا يطابق محتوى الصورة."})
        if width <= 0 or height <= 0 or width * height > settings.MAX_PASSPORT_IMAGE_PIXELS:
            raise ValidationError({"image": "أبعاد الصورة تتجاوز الحد المسموح."})
        upload.seek(0)
        with Image.open(upload) as source:
            image = ImageOps.exif_transpose(source)
            if image.mode not in {"RGB", "RGBA"}: image = image.convert("RGB")
            if image_format == "JPEG" and image.mode == "RGBA": image = image.convert("RGB")
            output = BytesIO()
            image.save(output, format=image_format, optimize=True)
        data = output.getvalue()
        if len(data) > settings.MAX_PASSPORT_UPLOAD_BYTES:
            raise PassportUploadTooLarge()
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise ValidationError({"image": "تعذر قراءة الصورة. استخدم صورة JPG أو PNG سليمة."}) from error
    ext = "png" if image_format == "PNG" else "jpg"
    safe_name = Path(upload.name or "passport").name.replace("\r", "").replace("\n", "")[:200]
    return ContentFile(data, name=f"passport.{ext}"), ("image/png" if image_format == "PNG" else "image/jpeg"), len(data), safe_name


def _save_document(passport, user, upload):
    clean_file, content_type, size, original_name = _clean_image(upload)
    document = PassportDocument(passport=passport, private_file=clean_file, original_filename=original_name, content_type=content_type, file_size=size, uploaded_by=user)
    try:
        document.save()
    except Exception:
        if document.private_file.name:
            document.private_file.storage.delete(document.private_file.name)
        raise
    return document


def _create_document_response(document, code=status.HTTP_201_CREATED):
    return Response(PassportDocumentSerializer(document).data, status=code)


class PassportListCreateView(ListCreateAPIView):
    permission_classes = [PassportAccessPermission]
    serializer_class = PassportSerializer
    queryset = Passport.objects.none()

    def get_queryset(self):
        qs = _passport_queryset(self.request.user).select_related("company", "customer", "created_by", "current_document")
        customer_id = self.request.query_params.get("customer_id")
        if customer_id: qs = qs.filter(customer_id=customer_id)
        term = self.request.query_params.get("search", "").strip()
        if term:
            qs = qs.filter(Q(customer__full_name__icontains=term) | Q(passport_number__icontains=term) |
                           Q(nationality__icontains=term) | Q(issuing_country__icontains=term))
        return qs

    @extend_schema(request=PassportWriteSerializer, responses={201: PassportSerializer})
    def post(self, request, *args, **kwargs):
        if request.user.role != "agent": raise NotFound()
        serializer = PassportWriteSerializer(data=request.data); serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        customer_id = data.pop("customer_id", None)
        if not customer_id: raise ValidationError({"customer_id": "حدد المسافر."})
        company = _company(request.user, data.pop("company_id", None))
        customer = Customer.objects.filter(pk=customer_id, company=company, is_active=True).first()
        if not customer or (request.user.role == "agent" and customer.agent_id != request.user.pk): raise NotFound()
        try:
            passport = Passport.objects.create(company=company, customer=customer, created_by=request.user, **data)
        except DjangoValidationError as error:
            raise ValidationError(error.message_dict) from error
        return Response(PassportSerializer(passport).data, status=status.HTTP_201_CREATED)


class PassportDetailView(GenericAPIView):
    permission_classes = [PassportAccessPermission]
    serializer_class = PassportSerializer
    queryset = Passport.objects.none()

    def get_object(self, pk):
        passport = _passport_queryset(self.request.user).select_related("company", "customer", "created_by", "current_document").filter(pk=pk).first()
        if not passport: raise NotFound()
        return passport

    def get(self, request, pk): return Response(PassportSerializer(self.get_object(pk)).data)

    @extend_schema(request=PassportWriteSerializer, responses=PassportSerializer)
    @transaction.atomic
    def patch(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        passport = self.get_object(pk)
        passport = Passport.objects.select_for_update(of=("self",)).get(pk=passport.pk)
        if passport.travel_request_links.filter(travel_request__status=TravelRequest.Status.SUBMITTED).exists():
            raise ValidationError({"passport": "لا يمكن تعديل بيانات مرتبطة بطلب مقدّم."})
        serializer = PassportWriteSerializer(passport, data=request.data, partial=True); serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        if "company_id" in data or "customer_id" in data: raise ValidationError({"customer_id": "لا يمكن تغيير ملكية جواز السفر."})
        for field, value in data.items(): setattr(passport, field, value)
        try: passport.save()
        except DjangoValidationError as error: raise ValidationError(error.message_dict) from error
        return Response(PassportSerializer(passport).data)


class PassportDocumentCreateView(GenericAPIView):
    permission_classes = [PassportAccessPermission]
    serializer_class = PassportImageOnlySerializer
    queryset = Passport.objects.none()

    @extend_schema(request=PassportImageOnlySerializer, responses={201: PassportDocumentSerializer})
    def post(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        passport = PassportDetailView(); passport.request = request
        obj = passport.get_object(pk)
        extra = set(request.data.keys()) - {"image"}
        if extra: raise ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(extra)})
        serializer = PassportImageOnlySerializer(data=request.data); serializer.is_valid(raise_exception=True)
        document = _save_document(obj, request.user, serializer.validated_data["image"])
        try:
            obj.current_document = document; obj.save(update_fields=["current_document", "updated_at"])
        except Exception:
            document.private_file.delete(save=False)
            raise
        return _create_document_response(document)


class PassportDocumentDetailView(GenericAPIView):
    permission_classes = [PassportAccessPermission]
    serializer_class = PassportDocumentSerializer
    queryset = PassportDocument.objects.none()

    def get_object(self, pk):
        doc = PassportDocument.objects.filter(pk=pk, passport__in=_passport_queryset(self.request.user)).select_related("passport", "passport__customer").first()
        if not doc: raise NotFound()
        return doc

    def lock_related_drafts(self, doc):
        ids = list(TravelRequestCustomer.objects.filter(passport_document=doc, travel_request__status=TravelRequest.Status.DRAFT).order_by("travel_request_id").values_list("travel_request_id", flat=True).distinct())
        list(TravelRequest.objects.select_for_update(of=("self",)).filter(pk__in=ids).order_by("pk"))
        return PassportDocument.objects.select_for_update(of=("self",)).get(pk=doc.pk)

    def get(self, request, pk): return Response(PassportDocumentSerializer(self.get_object(pk)).data)

    @transaction.atomic
    def delete(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        doc = self.lock_related_drafts(self.get_object(pk))
        if doc.travel_request_links.filter(travel_request__status=TravelRequest.Status.SUBMITTED).exists():
            raise ValidationError({"document": "لا يمكن حذف مستند مرتبط بطلب مقدّم."})
        TravelRequestCustomer.objects.filter(passport_document=doc, travel_request__status=TravelRequest.Status.DRAFT).update(passport_document=None)
        if doc.passport.current_document_id == doc.pk:
            doc.passport.current_document = doc.passport.documents.exclude(pk=doc.pk).first()
            doc.passport.save(update_fields=["current_document", "updated_at"])
        storage, stored_name = doc.private_file.storage, doc.private_file.name
        doc.delete()
        transaction.on_commit(lambda: storage.delete(stored_name))
        return Response(status=status.HTTP_204_NO_CONTENT)


class PassportDocumentDownloadView(PassportDocumentDetailView):
    def get(self, request, pk):
        doc = self.get_object(pk)
        try: handle = doc.private_file.open("rb")
        except (FileNotFoundError, ValueError): raise NotFound()
        response = FileResponse(handle, content_type=doc.content_type, as_attachment=True, filename=doc.original_filename)
        response["Cache-Control"] = "private, no-store, max-age=0"
        response["Pragma"] = "no-cache"
        response["X-Content-Type-Options"] = "nosniff"
        return response


class PassportDocumentReplaceView(PassportDocumentDetailView):
    serializer_class = PassportImageOnlySerializer
    http_method_names = ["post", "options"]

    @extend_schema(request=PassportImageOnlySerializer, responses={201: PassportDocumentSerializer})
    @transaction.atomic
    def post(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        old = self.lock_related_drafts(self.get_object(pk))
        if old.travel_request_links.filter(travel_request__status=TravelRequest.Status.SUBMITTED).exists():
            raise ValidationError({"document": "لا يمكن استبدال مستند مستخدم بطلب مقدّم."})
        extra = set(request.data.keys()) - {"image"}
        if extra: raise ValidationError({key: "هذا الحقل غير مسموح." for key in sorted(extra)})
        serializer = PassportImageOnlySerializer(data=request.data); serializer.is_valid(raise_exception=True)
        new = _save_document(old.passport, request.user, serializer.validated_data["image"])
        try:
            TravelRequestCustomer.objects.filter(passport_document=old, travel_request__status=TravelRequest.Status.DRAFT).update(passport_document=new)
            old.passport.current_document = new
            old.passport.save(update_fields=["current_document", "updated_at"])
        except Exception:
            new.private_file.delete(save=False)
            raise
        return _create_document_response(new)

class TravelRequestPassportUploadView(GenericAPIView):
    permission_classes = [PassportAccessPermission]
    serializer_class = UploadPassportImageSerializer
    queryset = TravelRequest.objects.none()

    @extend_schema(request=UploadPassportImageSerializer, responses={201: PassportDocumentSerializer})
    @transaction.atomic
    def post(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        travel = TravelRequest.objects.select_for_update(of=("self",)).filter(pk=pk, agent=request.user, company__is_active=True, status=TravelRequest.Status.DRAFT).first()
        if not travel or not AgentMembership.objects.filter(agent=request.user, company=travel.company, status="approved").exists(): raise NotFound()
        serializer = UploadPassportImageSerializer(data=request.data); serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data); upload = data.pop("image"); customer_id = data.pop("traveler_id", None); passport_id = data.pop("passport_id", None)
        if not customer_id: raise ValidationError({"traveler_id": "حدد المسافر المرتبط بالصورة."})
        link = TravelRequestCustomer.objects.select_for_update().filter(travel_request=travel, customer_id=customer_id, customer__agent=request.user).select_related("customer").first()
        if not link: raise NotFound()
        if passport_id:
            passport = Passport.objects.filter(pk=passport_id, company=travel.company, customer=link.customer).first()
            if not passport: raise NotFound()
            for field in ("passport_number", "issuing_country", "nationality", "issue_date", "expiry_date"):
                data.pop(field, None)
        else:
            passport_fields = {key: value for key, value in data.items() if key in {"passport_number", "issuing_country", "nationality", "issue_date", "expiry_date"}}
            try: passport = Passport.objects.create(company=travel.company, customer=link.customer, created_by=request.user, **passport_fields)
            except DjangoValidationError as error: raise ValidationError(error.message_dict) from error
        document = _save_document(passport, request.user, upload)
        try:
            passport.current_document = document; passport.save(update_fields=["current_document", "updated_at"])
            link.passport = passport; link.passport_document = document
            link.save(update_fields=["passport", "passport_document", "updated_at"])
        except DjangoValidationError as error:
            document.private_file.delete(save=False)
            raise ValidationError(error.message_dict) from error
        except Exception:
            document.private_file.delete(save=False)
            raise
        return _create_document_response(document)


class AssignTravelRequestPassportView(GenericAPIView):
    permission_classes = [PassportAccessPermission]
    serializer_class = AssignPassportSerializer
    queryset = TravelRequest.objects.none()

    @extend_schema(request=AssignPassportSerializer, responses={200: PassportDocumentSerializer})
    @transaction.atomic
    def post(self, request, pk):
        if request.user.role != "agent": raise NotFound()
        travel = TravelRequest.objects.select_for_update(of=("self",)).filter(pk=pk, agent=request.user, company__is_active=True, status=TravelRequest.Status.DRAFT).first()
        if not travel or not AgentMembership.objects.filter(agent=request.user, company=travel.company, status="approved").exists(): raise NotFound()
        serializer = AssignPassportSerializer(data=request.data); serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        link = TravelRequestCustomer.objects.select_for_update().filter(travel_request=travel, customer_id=data["traveler_id"], customer__agent=request.user).first()
        if not link: raise NotFound()
        passport = Passport.objects.filter(pk=data["passport_id"], company=travel.company, customer_id=link.customer_id).first()
        if not passport: raise NotFound()
        document = PassportDocument.objects.filter(pk=data["document_id"], passport=passport).first()
        if not document or not document.private_file or not document.private_file.storage.exists(document.private_file.name): raise NotFound()
        link.passport = passport; link.passport_document = document
        try: link.save(update_fields=["passport", "passport_document", "updated_at"])
        except DjangoValidationError as error: raise ValidationError(error.message_dict) from error
        return _create_document_response(document, code=status.HTTP_200_OK)
