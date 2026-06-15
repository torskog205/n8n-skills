import { NextResponse } from "next/server";
import { getSession } from "@/lib/session";
import { getContentItem, updateContentCaption } from "@/lib/repo";

export async function GET(_req: Request, { params }: { params: { id: string } }) {
  const { orgId } = getSession();
  const item = await getContentItem(orgId, params.id);
  if (!item) return NextResponse.json({ error: "not found" }, { status: 404 });
  return NextResponse.json({ item });
}

export async function PATCH(req: Request, { params }: { params: { id: string } }) {
  const { orgId } = getSession();
  const body = await req.json().catch(() => ({}));

  if (typeof body.caption !== "string") {
    return NextResponse.json({ error: "caption is required" }, { status: 400 });
  }

  const item = await updateContentCaption(orgId, params.id, body.caption);
  if (!item) return NextResponse.json({ error: "not found" }, { status: 404 });
  return NextResponse.json({ item });
}
