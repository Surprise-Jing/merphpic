import { useState, useCallback } from "react";
import {
  analyzeImage,
  getConcepts,
  generateImage,
  type AestheticProfile,
  type ConceptData,
  type GenerateResponse,
} from "@/lib/api";

export type Step = "upload" | "confirm" | "concept" | "result";

interface PipelineState {
  step: Step;
  imageId: string;
  imageFile: File | null;
  imageUrl: string;
  profile: AestheticProfile | null;
  concepts: ConceptData[];
  confirmedCharacter: string;
  message: string;
  result: GenerateResponse | null;
  loading: boolean;
  error: string;
}

const INITIAL: PipelineState = {
  step: "upload",
  imageId: "",
  imageFile: null,
  imageUrl: "",
  profile: null,
  concepts: [],
  confirmedCharacter: "",
  message: "",
  result: null,
  loading: false,
  error: "",
};

export function usePipeline() {
  const [state, setState] = useState<PipelineState>(INITIAL);

  const setError = (error: string) => setState((s) => ({ ...s, error, loading: false }));
  const clearError = () => setState((s) => ({ ...s, error: "" }));

  const upload = useCallback(async (file: File, message: string, wantConfirm: boolean) => {
    setState((s) => ({ ...s, loading: true, error: "", message }));
    try {
      const imageUrl = URL.createObjectURL(file);
      const data = await analyzeImage(file);
      const nextStep: Step = wantConfirm ? "confirm" : "concept";

      let confirmedCharacter = "";
      let concepts: ConceptData[] = [];

      if (!wantConfirm) {
        const best = data.aesthetic_profile.possible_characters.reduce(
          (a, b) => (a.confidence > b.confidence ? a : b),
          { name: "", confidence: 0 }
        );
        confirmedCharacter = best.name.includes("未知") ? "" : best.name;
        const conceptsRes = await getConcepts(data.image_id, confirmedCharacter, message);
        concepts = conceptsRes.concepts;
      }

      setState((s) => ({
        ...s,
        step: wantConfirm ? "confirm" : "concept",
        imageId: data.image_id,
        imageFile: file,
        imageUrl,
        profile: data.aesthetic_profile,
        confirmedCharacter,
        concepts,
        loading: false,
      }));
    } catch (e: any) {
      setError(e.message || "上传失败");
    }
  }, []);

  const confirmChar = useCallback(async (character: string) => {
    setState((s) => ({ ...s, loading: true, error: "", confirmedCharacter: character }));
    try {
      const conceptsRes = await getConcepts(state.imageId, character, state.message);
      setState((s) => ({
        ...s,
        step: "concept",
        confirmedCharacter: character,
        concepts: conceptsRes.concepts,
        loading: false,
      }));
    } catch (e: any) {
      setError(e.message || "获取概念失败");
    }
  }, [state.imageId, state.message]);

  const generate = useCallback(async (conceptIndex: number) => {
    setState((s) => ({ ...s, loading: true, error: "" }));
    try {
      const result = await generateImage(
        state.imageId,
        state.confirmedCharacter,
        conceptIndex,
        state.message
      );
      setState((s) => ({ ...s, step: "result", result, loading: false }));
    } catch (e: any) {
      setError(e.message || "生成失败");
    }
  }, [state.imageId, state.confirmedCharacter, state.message]);

  const goToStep = useCallback((step: Step) => {
    setState((s) => ({ ...s, step, error: "" }));
  }, []);

  const reset = useCallback(() => {
    if (state.imageUrl) URL.revokeObjectURL(state.imageUrl);
    setState(INITIAL);
  }, [state.imageUrl]);

  return { state, upload, confirmChar, generate, goToStep, reset, clearError };
}
