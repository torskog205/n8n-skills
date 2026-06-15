import { NextResponse } from "next/server";
import { getSession } from "@/lib/session";
import { listContentItems } from "@/lib/repo";

export async function GET() {
  const { orgId } = getSession();
  const items = await listContentItems(orgId);
  return NextResponse.json({ items });
}
