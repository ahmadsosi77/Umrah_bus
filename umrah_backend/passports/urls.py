from django.urls import path

from .views import PassportDetailView, PassportDocumentCreateView, PassportDocumentDetailView, PassportDocumentDownloadView, PassportDocumentReplaceView, PassportListCreateView

urlpatterns = [
    path("documents/<uuid:pk>/download/", PassportDocumentDownloadView.as_view(), name="passport-document-download"),
    path("documents/<uuid:pk>/replace/", PassportDocumentReplaceView.as_view(), name="passport-document-replace"),
    path("documents/<uuid:pk>/", PassportDocumentDetailView.as_view(), name="passport-document-detail"),
    path("<uuid:pk>/documents/", PassportDocumentCreateView.as_view(), name="passport-document-create"),
    path("<uuid:pk>/", PassportDetailView.as_view(), name="passport-detail"),
    path("", PassportListCreateView.as_view(), name="passport-list"),
]
