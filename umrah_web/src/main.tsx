import "./styles/global.css";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "sonner";
import { query } from "@/api/axios";
import App from "./App";

createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <QueryClientProvider client={query}>
      <App />
      <Toaster />
    </QueryClientProvider>
  </BrowserRouter>,
);
