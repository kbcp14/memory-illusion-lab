export interface VisualImageItem {
  id: string;
  label: string;
  path: string;
  category: "Nature" | "Transportation" | "Household" | "Tools & Hardware" | "Everyday Objects" | "Instruments";
  defaultPool: "target" | "distractor";
  svgFallback?: string;
}

export const VISUAL_MEMORY_MANIFEST: Record<string, VisualImageItem> = {
  // Target items (available for study presentation)
  apple: {
    id: "apple",
    label: "Apple",
    path: "/images/visual-memory/apple.svg",
    category: "Nature",
    defaultPool: "target",
  },
  bicycle: {
    id: "bicycle",
    label: "Bicycle",
    path: "/images/visual-memory/bicycle.svg",
    category: "Transportation",
    defaultPool: "target",
  },
  bridge: {
    id: "bridge",
    label: "Bridge",
    path: "/images/visual-memory/bridge.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },
  camera: {
    id: "camera",
    label: "Camera",
    path: "/images/visual-memory/camera.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },
  candle: {
    id: "candle",
    label: "Candle",
    path: "/images/visual-memory/candle.svg",
    category: "Household",
    defaultPool: "target",
  },
  door: {
    id: "door",
    label: "Door",
    path: "/images/visual-memory/door.svg",
    category: "Household",
    defaultPool: "target",
  },
  fish: {
    id: "fish",
    label: "Fish",
    path: "/images/visual-memory/fish.svg",
    category: "Nature",
    defaultPool: "target",
  },
  guitar: {
    id: "guitar",
    label: "Guitar",
    path: "/images/visual-memory/guitar.svg",
    category: "Instruments",
    defaultPool: "target",
  },
  hammer: {
    id: "hammer",
    label: "Hammer",
    path: "/images/visual-memory/hammer.svg",
    category: "Tools & Hardware",
    defaultPool: "target",
  },
  house: {
    id: "house",
    label: "House",
    path: "/images/visual-memory/house.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },
  lamp: {
    id: "lamp",
    label: "Lamp",
    path: "/images/visual-memory/lamp.svg",
    category: "Household",
    defaultPool: "target",
  },
  map: {
    id: "map",
    label: "Map",
    path: "/images/visual-memory/map.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },
  moon: {
    id: "moon",
    label: "Moon",
    path: "/images/visual-memory/moon.svg",
    category: "Nature",
    defaultPool: "target",
  },
  pen: {
    id: "pen",
    label: "Pen",
    path: "/images/visual-memory/pen.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },
  phone: {
    id: "phone",
    label: "Phone",
    path: "/images/visual-memory/phone.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },
  piano: {
    id: "piano",
    label: "Piano",
    path: "/images/visual-memory/piano.svg",
    category: "Instruments",
    defaultPool: "target",
  },
  ship: {
    id: "ship",
    label: "Ship",
    path: "/images/visual-memory/ship.svg",
    category: "Transportation",
    defaultPool: "target",
  },
  star: {
    id: "star",
    label: "Star",
    path: "/images/visual-memory/star.svg",
    category: "Nature",
    defaultPool: "target",
  },
  table: {
    id: "table",
    label: "Table",
    path: "/images/visual-memory/table.svg",
    category: "Household",
    defaultPool: "target",
  },
  tree: {
    id: "tree",
    label: "Tree",
    path: "/images/visual-memory/tree.svg",
    category: "Nature",
    defaultPool: "target",
  },
  chair: {
    id: "chair",
    label: "Chair",
    path: "/images/visual-memory/chair.svg",
    category: "Household",
    defaultPool: "target",
  },
  umbrella: {
    id: "umbrella",
    label: "Umbrella",
    path: "/images/visual-memory/umbrella.svg",
    category: "Everyday Objects",
    defaultPool: "target",
  },

  // Distractor Foils (never shown during study phase)
  balloon: {
    id: "balloon",
    label: "Balloon",
    path: "/images/visual-memory/balloon.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  boot: {
    id: "boot",
    label: "Boot",
    path: "/images/visual-memory/boot.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  bucket: {
    id: "bucket",
    label: "Bucket",
    path: "/images/visual-memory/bucket.svg",
    category: "Tools & Hardware",
    defaultPool: "distractor",
  },
  clock: {
    id: "clock",
    label: "Clock",
    path: "/images/visual-memory/clock.svg",
    category: "Household",
    defaultPool: "distractor",
  },
  cloud: {
    id: "cloud",
    label: "Cloud",
    path: "/images/visual-memory/cloud.svg",
    category: "Nature",
    defaultPool: "distractor",
  },
  coin: {
    id: "coin",
    label: "Coin",
    path: "/images/visual-memory/coin.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  comb: {
    id: "comb",
    label: "Comb",
    path: "/images/visual-memory/comb.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  crown: {
    id: "crown",
    label: "Crown",
    path: "/images/visual-memory/crown.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  cup: {
    id: "cup",
    label: "Cup",
    path: "/images/visual-memory/cup.svg",
    category: "Household",
    defaultPool: "distractor",
  },
  egg: {
    id: "egg",
    label: "Egg",
    path: "/images/visual-memory/egg.svg",
    category: "Nature",
    defaultPool: "distractor",
  },
  fan: {
    id: "fan",
    label: "Fan",
    path: "/images/visual-memory/fan.svg",
    category: "Household",
    defaultPool: "distractor",
  },
  flag: {
    id: "flag",
    label: "Flag",
    path: "/images/visual-memory/flag.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  glass: {
    id: "glass",
    label: "Glass",
    path: "/images/visual-memory/glass.svg",
    category: "Household",
    defaultPool: "distractor",
  },
  globe: {
    id: "globe",
    label: "Globe",
    path: "/images/visual-memory/globe.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  key: {
    id: "key",
    label: "Key",
    path: "/images/visual-memory/key.svg",
    category: "Tools & Hardware",
    defaultPool: "distractor",
  },
  knife: {
    id: "knife",
    label: "Knife",
    path: "/images/visual-memory/knife.svg",
    category: "Tools & Hardware",
    defaultPool: "distractor",
  },
  ladder: {
    id: "ladder",
    label: "Ladder",
    path: "/images/visual-memory/ladder.svg",
    category: "Tools & Hardware",
    defaultPool: "distractor",
  },
  leaf: {
    id: "leaf",
    label: "Leaf",
    path: "/images/visual-memory/leaf.svg",
    category: "Nature",
    defaultPool: "distractor",
  },
  lens: {
    id: "lens",
    label: "Magnifying Lens",
    path: "/images/visual-memory/lens.svg",
    category: "Tools & Hardware",
    defaultPool: "distractor",
  },
  mirror: {
    id: "mirror",
    label: "Mirror",
    path: "/images/visual-memory/mirror.svg",
    category: "Household",
    defaultPool: "distractor",
  },
  book: {
    id: "book",
    label: "Book",
    path: "/images/visual-memory/book.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
  bell: {
    id: "bell",
    label: "Bell",
    path: "/images/visual-memory/bell.svg",
    category: "Everyday Objects",
    defaultPool: "distractor",
  },
};

export function getVisualItem(id: string): VisualImageItem {
  const norm = id.trim().toLowerCase();
  if (VISUAL_MEMORY_MANIFEST[norm]) {
    return VISUAL_MEMORY_MANIFEST[norm];
  }
  return {
    id: norm,
    label: norm.charAt(0).toUpperCase() + norm.slice(1),
    path: `/images/visual-memory/${norm}.svg`,
    category: "Everyday Objects",
    defaultPool: "distractor",
  };
}
