import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { v2 as cloudinary } from "cloudinary";
import { env, mockStorage } from "../lib/env";
import type { GeneratedImage } from "./image";

/**
 * Persist a generated image and return a publicly servable URL.
 *
 * Real path: upload to Cloudinary, return the secure_url (a real CDN URL).
 * Mock path: write the file to /public/generated and return its app-relative
 * URL, so generated media persists and is viewable without a Cloudinary account.
 */
export async function uploadImage(
  image: GeneratedImage,
  publicId: string,
): Promise<string> {
  if (mockStorage) {
    const dir = path.join(process.cwd(), "public", "generated");
    await mkdir(dir, { recursive: true });
    const filename = `${publicId}.${image.ext}`;
    await writeFile(path.join(dir, filename), image.buffer);
    return `/generated/${filename}`;
  }

  cloudinary.config({
    cloud_name: env.cloudinaryCloudName,
    api_key: env.cloudinaryApiKey,
    api_secret: env.cloudinaryApiSecret,
  });

  const dataUri = `data:${image.contentType};base64,${image.buffer.toString("base64")}`;
  const res = await cloudinary.uploader.upload(dataUri, {
    folder: "persona-studio",
    public_id: publicId,
    overwrite: true,
    resource_type: "image",
  });
  return res.secure_url;
}
