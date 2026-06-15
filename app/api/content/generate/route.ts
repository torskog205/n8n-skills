import { NextResponse } from "next/server";
import { getSession } from "@/lib/session";
import { getBrandProfile } from "@/lib/repo";
import { enqueueGeneration } from "@/lib/enqueue";

export async function POST(req: Request) {
  const { orgId } = getSession();
  const body = await req.json().catch(() => ({}));
  const brandProfileId = String(body.brandProfileId ?? "");

  if (!brandProfileId) {
    return NextResponse.json({ error: "brandProfileId is required" }, { status: 400 });
  }

  const profile = await getBrandProfile(orgId, brandProfileId);
  if (!profile) {
    return NextResponse.json({ error: "persona not found" }, { status: 404 });
  }

  const item = await enqueueGeneration(orgId, brandProfileId);
  return NextResponse.json({ item }, { status: 202 });
}
