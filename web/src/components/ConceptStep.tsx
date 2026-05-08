import { useState } from "react";
import type { ConceptData } from "@/lib/api";

interface Props {
  concepts: ConceptData[];
  loading: boolean;
  onGenerate: (index: number) => void;
}

const EMOJIS: Record<string, string> = {
  "柔": "🌸",
  "暖": "🌅",
  "冰": "❄️",
  "冷": "❄️",
  "暗": "🌙",
  "金": "✨",
  "花": "🌺",
  "星": "⭐",
  "光": "💫",
};

function pickEmoji(keywords: string[]): string {
  const text = keywords.join("");
  for (const [key, emoji] of Object.entries(EMOJIS)) {
    if (text.includes(key)) return emoji;
  }
  return "🎨";
}

export function ConceptStep({ concepts, loading, onGenerate }: Props) {
  const [selected, setSelected] = useState(0);

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-5">
      <div className="text-center mb-4">
        <h2 className="text-lg font-semibold">选择风格方案</h2>
        <p className="text-xs text-gray-400 mt-1">
          为你生成了 3 个方案，点击选择
        </p>
      </div>

      <div className="flex gap-3 max-w-lg w-full mb-4">
        {concepts.map((c, i) => (
          <button
            key={i}
            className={`flex-1 rounded-xl p-4 text-center transition-all ${
              selected === i
                ? "bg-primary/10 border-2 border-primary/30"
                : "bg-white/60 border border-gray-200 hover:border-primary/20"
            }`}
            onClick={() => setSelected(i)}
          >
            <div className="text-2xl mb-2">
              {pickEmoji(c.aesthetic_keywords)}
            </div>
            <div className="font-semibold text-sm mb-1">{c.name}</div>
            <div className="text-xs text-gray-500 leading-relaxed">
              {c.description}
            </div>
            <div className="mt-2 inline-block text-[10px] px-2 py-0.5 rounded bg-primary/5 text-primary/70">
              {c.background_complexity}
            </div>
          </button>
        ))}
      </div>

      <button
        className="btn-primary text-sm disabled:opacity-50"
        disabled={loading}
        onClick={() => onGenerate(selected)}
      >
        {loading ? "生成中..." : "开始生成"}
      </button>
    </div>
  );
}
