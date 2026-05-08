import { useState, useRef, type DragEvent } from "react";

interface Props {
  loading: boolean;
  onUpload: (file: File, message: string, wantConfirm: boolean) => void;
}

export function UploadStep({ loading, onUpload }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [message, setMessage] = useState("");
  const [wantConfirm, setWantConfirm] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  function handleFile(f: File) {
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  function handleDrop(e: DragEvent) {
    e.preventDefault();
    setDragOver(false);
    const f = e.dataTransfer.files[0];
    if (f && f.type.startsWith("image/")) handleFile(f);
  }

  function handleSubmit() {
    if (file) onUpload(file, message, wantConfirm);
  }

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-5">
      <div
        className={`glass-card p-10 text-center max-w-sm w-full cursor-pointer transition-all ${
          dragOver ? "border-primary/50 scale-[1.02]" : ""
        }`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => !file && inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept="image/png,image/jpeg"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) handleFile(f);
          }}
        />

        {preview ? (
          <img
            src={preview}
            alt="预览"
            className="w-24 h-24 object-cover rounded-lg mx-auto mb-3"
          />
        ) : (
          <div className="w-14 h-14 bg-gradient-to-br from-purple-100 to-pink-100 rounded-xl mx-auto mb-3 flex items-center justify-center text-2xl">
            📷
          </div>
        )}

        <p className="font-medium text-sm">
          {file ? file.name : "拖拽谷子照片到这里"}
        </p>
        <p className="text-xs text-gray-400 mt-1">
          {file ? "点击更换文件" : "或点击选择文件 · 支持 JPG / PNG"}
        </p>

        {!file && (
          <button className="btn-primary mt-4 text-sm">选择文件</button>
        )}
      </div>

      <div className="mt-4 max-w-sm w-full space-y-3">
        <div>
          <label className="text-xs text-gray-500 block mb-1">
            描述你想要的风格（可选）
          </label>
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="帅气一点、可爱风、暗黑系..."
            className="w-full glass-card px-3 py-2 text-sm outline-none placeholder:text-gray-400"
          />
        </div>

        <label className="flex items-center gap-2 text-sm cursor-pointer">
          <div
            className={`w-9 h-5 rounded-full relative transition-colors ${
              wantConfirm ? "bg-primary" : "bg-gray-200"
            }`}
            onClick={() => setWantConfirm(!wantConfirm)}
          >
            <div
              className={`w-4 h-4 bg-white rounded-full absolute top-0.5 transition-all shadow-sm ${
                wantConfirm ? "left-[18px]" : "left-0.5"
              }`}
            />
          </div>
          <span className="text-gray-600">我要确认角色</span>
        </label>

        {file && (
          <button
            className="btn-primary w-full text-sm disabled:opacity-50"
            disabled={loading}
            onClick={handleSubmit}
          >
            {loading ? "分析中..." : "开始分析"}
          </button>
        )}
      </div>
    </div>
  );
}
