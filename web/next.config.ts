import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Without this, Next.js can pick the wrong folder if it finds another project higher up.
  turbopack: { root: __dirname },
};

export default nextConfig;
