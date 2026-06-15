import { NextResponse } from "next/server";
import { getSession } from "@/lib/session";
import { enqueueRegeneration } from "@/lib/enqueue";

export async function POST(_req: Request, { params }: { params: { id: string } }) {
  const { orgId } = getSession();
  const item = await enqueueRegeneration(orgId, params.id);
  if (!item) return NextResponse.json({ error: "not found" }, { status: 404 });
  return NextResponse.json({ item }, { status: 202 });
}
