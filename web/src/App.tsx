import { StepIndicator } from "@/components/StepIndicator";
import { UploadStep } from "@/components/UploadStep";
import { ConfirmStep } from "@/components/ConfirmStep";
import { ConceptStep } from "@/components/ConceptStep";
import { ResultStep } from "@/components/ResultStep";
import { usePipeline } from "@/hooks/usePipeline";

export default function App() {
  const { state, upload, confirmChar, generate, goToStep, reset, clearError } =
    usePipeline();

  return (
    <div className="min-h-screen flex flex-col">
      <StepIndicator current={state.step} />

      {state.error && (
        <div className="mx-auto mt-2 px-4 py-2 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600 flex items-center gap-2">
          <span>{state.error}</span>
          <button
            className="text-red-400 hover:text-red-600"
            onClick={clearError}
          >
            ✕
          </button>
        </div>
      )}

      {state.step === "upload" && (
        <UploadStep loading={state.loading} onUpload={upload} />
      )}

      {state.step === "confirm" && state.profile && (
        <ConfirmStep
          profile={state.profile}
          imageUrl={state.imageUrl}
          loading={state.loading}
          onConfirm={confirmChar}
        />
      )}

      {state.step === "concept" && (
        <ConceptStep
          concepts={state.concepts}
          loading={state.loading}
          onGenerate={generate}
        />
      )}

      {state.step === "result" && state.result && (
        <ResultStep
          result={state.result}
          originalImageUrl={state.imageUrl}
          onChangeConcept={() => goToStep("concept")}
          onReset={reset}
        />
      )}
    </div>
  );
}
