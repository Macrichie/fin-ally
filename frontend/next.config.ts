import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  images: { unoptimized: true },
  // rewrites only apply during `next dev`, not static export
  ...(process.env.NODE_ENV !== "production" ? { async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://localhost:8000/api/:path*",
      },
    ];
  }} : {}),
};

export default nextConfig;
