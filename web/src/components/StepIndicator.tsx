import type { Step } from "@/hooks/usePipeline";

const STEPS: { key: Step; label: string }[] = [
  { key: "upload", label: "上传" },
  { key: "confirm", label: "确认" },
  { key: "concept", label: "风格" },
  { key: "result", label: "结果" },
];

const ORDER: Step[] = ["upload", "confirm", "concept", "result"];

function stepIndex(step: Step) {
  return ORDER.indexOf(step);
}

export function StepIndicator({ current }: { current: Step }) {
  const currentIdx = stepIndex(current);

  return (
    <header className="flex items-center justify-between px-8 py-4">
      <span className="text-xl font-bold text-primary tracking-wider">
        merchpic
      </span>
      <nav className="flex gap-5 text-sm">
        {STEPS.map(({ key, label }) => {
          const idx = stepIndex(key);
          if (idx < currentIdx) {
            return (
              <span key={key} className="text-emerald-500">
                ✓ {label}
              </span>
            );
          }
          if (idx === currentIdx) {
            return (
              <span key={key} className="text-primary font-semibold">
                ● {label}
              </span>
            );
          }
          return (
            <span key={key} className="text-gray-300">
              ○ {label}
            </span>
          );
        })}
      </nav>
    </header>
  );
}
