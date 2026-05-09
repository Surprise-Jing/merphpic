import type { GenerateResponse } from "@/lib/api";

interface Props {
  result: GenerateResponse;
  originalImageUrl: string;
  onChangeConcept: () => void;
  onReset: () => void;
}

export function ResultStep({ result, originalImageUrl, onChangeConcept, onReset }: Props) {
  const generatedUrl = `/outputs/${result.image_path.split("/").pop()}`;

  function handleDownload() {
    const a = document.createElement("a");
    a.href = generatedUrl;
    a.download = `merchpic_${Date.now()}.png`;
    a.click();
  }

  return (
    <div className="flex-1 flex flex-col items-center justify-center px-8 py-6">
      <div className="flex gap-8 items-center mb-8">
        <div className="text-center">
          <img
            src={originalImageUrl}
            alt="原图"
            className="w-56 h-56 object-cover rounded-xl shadow-sm"
          />
          <p className="text-sm text-gray-400 mt-3">上传的照片</p>
        </div>

        <span className="text-3xl text-primary/60">→</span>

        <div className="text-center">
          <img
            src={generatedUrl}
            alt="生成结果"
            className="w-56 h-56 object-cover rounded-xl shadow-md ring-2 ring-primary/20"
          />
          <p className="text-sm text-primary font-medium mt-3">生成结果</p>
        </div>
      </div>

      <div className="flex gap-3">
        <button className="btn-primary text-sm" onClick={handleDownload}>
          下载图片
        </button>
        <button className="btn-secondary text-sm" onClick={onChangeConcept}>
          换个方案
        </button>
        <button className="btn-secondary text-sm" onClick={onReset}>
          重新开始
        </button>
      </div>
    </div>
  );
}
