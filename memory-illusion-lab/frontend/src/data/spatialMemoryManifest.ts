export interface SpatialObjectItem {
  id: string;
  name: string;
  path: string;
  color: string;
}

export const SPATIAL_OBJECTS: SpatialObjectItem[] = [
  { id: "apple", name: "Apple", path: "/images/spatial-memory/apple.svg", color: "#DC2626" },
  { id: "key", name: "Key", path: "/images/spatial-memory/key.svg", color: "#D97706" },
  { id: "clock", name: "Clock", path: "/images/spatial-memory/clock.svg", color: "#0284C7" },
  { id: "book", name: "Book", path: "/images/spatial-memory/book.svg", color: "#2563EB" },
  { id: "bell", name: "Bell", path: "/images/spatial-memory/bell.svg", color: "#F59E0B" },
  { id: "star", name: "Star", path: "/images/spatial-memory/star.svg", color: "#EAB308" },
  { id: "cup", name: "Cup", path: "/images/spatial-memory/cup.svg", color: "#06B6D4" },
  { id: "lamp", name: "Lamp", path: "/images/spatial-memory/lamp.svg", color: "#F97316" },
];

export function getSpatialObject(id: string): SpatialObjectItem | undefined {
  return SPATIAL_OBJECTS.find((o) => o.id.toLowerCase() === id.toLowerCase());
}
