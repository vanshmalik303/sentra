import { askBackend, getOwner } from "@/lib/api";

export async function DELETE(_request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const owner = await getOwner();
  if (!owner) return new Response(null, { status: 404 });

  try {
    const response = await askBackend(`/scans/${encodeURIComponent(id)}`, owner, { method: "DELETE" });
    return new Response(null, { status: response.status });
  } catch (error) {
    console.error(error);
    return new Response(null, { status: 503 });
  }
}
