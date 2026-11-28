"use client";

import dynamic from "next/dynamic";

const MapView = dynamic(() => import("./MapViewInner"), {
  ssr: false,
  loading: () => (
    <div className="h-full w-full bg-mist-100 animate-pulse rounded-xl" />
  ),
});

export default MapView;
