import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "sonner";
import { query } from "@/core";
import App from "./App";
import "@fontsource/ibm-plex-sans-arabic/arabic-400.css";
import "@fontsource/ibm-plex-sans-arabic/arabic-600.css";
import "@fontsource-variable/inter";
import "./style.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <QueryClientProvider client={query}>
      <App />
      <Toaster />
    </QueryClientProvider>
  </BrowserRouter>,
);
