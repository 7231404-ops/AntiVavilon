export type SlideType = 'cover' | 'tech' | 'infra' | 'analysis' | 'benchmark' | 'architecture';

export interface SlideData {
  id: number;
  type: SlideType;
  tag: string;
  title: string;
  subtitle?: string;
  lead?: string;
  body?: string;
  metrics?: Array<{ label: string; value: string; change?: string }>;
  chips?: string[];
  quote?: { text: string; author: string };
  rawTranscriptRef?: string;
}
