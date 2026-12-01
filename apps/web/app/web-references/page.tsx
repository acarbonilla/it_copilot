import { notFound } from "next/navigation";
import { WebReferencesWorkspace } from "@/components/web-references-workspace";

export default function WebReferencesPage() {
  if (process.env.NEXT_PUBLIC_WEB_REFERENCES_ENABLED !== "true") notFound();
  return <WebReferencesWorkspace />;
}
