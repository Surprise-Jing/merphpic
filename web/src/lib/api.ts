const BASE = "";

export interface CharacterCandidate {
  name: string;
  confidence: number;
}

export interface AestheticProfile {
  possible_characters: CharacterCandidate[];
  visual_clues: string[];
  merch_type_guess: string;
  color_palette: string;
  mood: string;
  confirmed_character: string;
}

export interface AnalyzeResponse {
  image_id: string;
  aesthetic_profile: AestheticProfile;
}

export interface ConceptData {
  name: string;
  description: string;
  aesthetic_keywords: string[];
  lighting_style: string;
  composition_rules: {
    subject_priority: string;
    background_priority: string;
    centered: boolean;
    occlusion_allowed: boolean;
  };
  background_complexity: string;
}

export interface ConceptsResponse {
  concepts: ConceptData[];
}

export interface GenerateResponse {
  image_path: string;
  aesthetic_profile: AestheticProfile;
  concepts: ConceptData[];
  selected_concept: ConceptData;
  prompt_package: {
    prompt: string;
    negative_prompt: string;
    layout: string;
  };
}

export async function analyzeImage(file: File): Promise<AnalyzeResponse> {
  const form = new FormData();
  form.append("image", file);
  const res = await fetch(`${BASE}/analyze`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`分析失败: ${res.status}`);
  return res.json();
}

export async function getConcepts(
  imageId: string,
  confirmedCharacter: string,
  message: string
): Promise<ConceptsResponse> {
  const form = new FormData();
  form.append("image_id", imageId);
  form.append("confirmed_character", confirmedCharacter);
  form.append("message", message);
  const res = await fetch(`${BASE}/concepts`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`获取概念失败: ${res.status}`);
  return res.json();
}

export async function generateImage(
  imageId: string,
  confirmedCharacter: string,
  conceptIndex: number,
  message: string
): Promise<GenerateResponse> {
  const form = new FormData();
  form.append("image_id", imageId);
  form.append("confirmed_character", confirmedCharacter);
  form.append("concept_index", String(conceptIndex));
  form.append("message", message);
  const res = await fetch(`${BASE}/generate`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`生成失败: ${res.status}`);
  return res.json();
}
