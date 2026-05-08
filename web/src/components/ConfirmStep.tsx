import { useState } from "react";
import type { AestheticProfile } from "@/lib/api";

interface Props {
  profile: AestheticProfile;
  imageUrl: string;
  loading: boolean;
  onConfirm: (character: string) => void;
}

export function ConfirmStep({ profile, imageUrl, loading, onConfirm }: Props) {
  const [selected, setSelected] = useState(
    profile.possible_characters[0]?.name || ""
  );
  const [custom, setCustom] = useState("");

  function handleConfirm() {
    onConfirm(custom || selected);
  }

  function handleSkip() {
    onConfirm("");
  }

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-5">
      <div className="text-center mb-4">
        <h2 className="text-lg font-semibold">识别到以下角色</h2>
        <p className="text-xs text-gray-400 mt-1">
          请确认角色，或手动输入正确的角色名
        </p>
      </div>

      <img
        src={imageUrl}
        alt="上传的谷子"
        className="w-20 h-20 object-cover rounded-xl mb-4"
      />

      <div className="flex gap-2 mb-4 flex-wrap justify-center">
        {profile.possible_characters.map((c) => (
          <button
            key={c.name}
            className={`rounded-xl px-5 py-2 text-center transition-all ${
              selected === c.name && !custom
                ? "bg-primary/10 border-2 border-primary/40"
                : "bg-white/60 border border-gray-200 hover:border-primary/30"
            }`}
            onClick={() => { setSelected(c.name); setCustom(""); }}
          >
            <span className="font-semibold text-sm">{c.name}</span>
            <span className="text-xs text-gray-400 ml-1">
              {Math.round(c.confidence * 100)}%
            </span>
          </button>
        ))}
      </div>

      <div className="max-w-xs w-full mb-4">
        <input
          type="text"
          value={custom}
          onChange={(e) => setCustom(e.target.value)}
          placeholder="手动输入角色名..."
          className="w-full glass-card px-3 py-2 text-sm outline-none placeholder:text-gray-400"
        />
      </div>

      <div className="flex gap-3">
        <button
          className="btn-secondary text-sm"
          disabled={loading}
          onClick={handleSkip}
        >
          跳过
        </button>
        <button
          className="btn-primary text-sm disabled:opacity-50"
          disabled={loading}
          onClick={handleConfirm}
        >
          {loading ? "加载中..." : "确认"}
        </button>
      </div>
    </div>
  );
}
