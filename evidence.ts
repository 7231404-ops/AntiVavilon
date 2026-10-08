import { z } from 'zod';

export const VerificationStatusSchema = z.enum([
  'VERIFIED',
  'UNVERIFIED_ASSERTION',
  'DISPUTED',
  'SYNTHETIC'
]);

export type VerificationStatus = z.infer<typeof VerificationStatusSchema>;

export const EvidenceAnchorSchema = z.object({
  claimId: z.string().regex(/^CLM-[\w-]+$/, 'claimId must match format CLM-XXXX'),
  sourceUri: z.string().optional(),
  transcriptOffset: z.object({
    startLine: z.number().int().nonnegative().optional(),
    endLine: z.number().int().nonnegative().optional(),
    timestamp: z.string().optional()
  }).optional(),
  sha256: z.string().regex(/^[a-f0-9]{64}$/i, 'sha256 must be a 64-char hex string').optional(),
  status: VerificationStatusSchema,
  riskNote: z.string().optional()
}).refine((data) => {
  // A18 Rule: No evidence -> no verification
  if (data.status === 'VERIFIED') {
    return Boolean(data.sha256 || data.sourceUri);
  }
  return true;
}, {
  message: "Rule violation: status 'VERIFIED' requires sha256 hash or sourceUri (No evidence -> no verification)"
});

export type EvidenceAnchor = z.infer<typeof EvidenceAnchorSchema>;

export const A18SlideClaimSchema = z.object({
  text: z.string().min(1, 'Claim text cannot be empty'),
  evidence: EvidenceAnchorSchema
});

export type A18SlideClaim = z.infer<typeof A18SlideClaimSchema>;

export const SlideTypeSchema = z.enum([
  'cover',
  'tech',
  'infra',
  'analysis',
  'benchmark',
  'architecture'
]);

export const A18StoryDSLSchema = z.object({
  schemaVersion: z.literal('1.0.0-a18'),
  meta: z.object({
    datasetId: z.string().min(1),
    compiledAt: z.string().datetime({ offset: true }).or(z.string()),
    author: z.string().min(1),
    protocol: z.literal('A18.OS.TRANSCRIPT_ONLY')
  }),
  slides: z.array(
    z.object({
      id: z.number().int().positive(),
      type: SlideTypeSchema,
      tag: z.string(),
      title: z.string().min(1),
      subtitle: z.string().optional(),
      lead: z.string().optional(),
      claims: z.array(A18SlideClaimSchema).min(1, 'Every slide must contain at least one claim'),
      metrics: z.array(
        z.object({
          label: z.string(),
          value: z.string(),
          verified: z.boolean()
        })
      ).optional(),
      chips: z.array(z.string()).optional()
    })
  ).min(1, 'Story must contain at least one slide')
});

export type A18StoryDSL = z.infer<typeof A18StoryDSLSchema>;

export function validateStoryManifest(manifest: unknown): { success: boolean; data?: A18StoryDSL; error?: z.ZodError } {
  const result = A18StoryDSLSchema.safeParse(manifest);
  if (result.success) {
    return { success: true, data: result.data };
  }
  return { success: false, error: result.error };
}
