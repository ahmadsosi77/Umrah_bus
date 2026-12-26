import "./styles/global.css";
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "sonner";
import { query } from "@/api/axios";
import App from "./App";

const router = createBrowserRouter([{ path: "*", element: <App /> }]);
createRoot(document.getElementById("root")!).render(
  <>
    <QueryClientProvider client={query}>
      <RouterProvider router={router} />
      <Toaster />
    </QueryClientProvider>
  </>,
);
