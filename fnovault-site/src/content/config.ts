import { defineCollection, z } from 'astro:content';

const articles = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    primary_keyword: z.string().optional(),
    secondary_keywords: z.array(z.string()).optional().default([]),
    meta_description: z.string().optional(),
    faq_schema: z
      .array(z.object({ q: z.string(), a: z.string() }))
      .optional()
      .default([]),
    reviewed_by: z.string().optional(),
    updated: z.string().optional(),
    published: z.string().optional(),
    geo_answer: z.string().optional(),
    geo_sources: z
      .array(z.object({ title: z.string(), url: z.string().url() }))
      .optional()
      .default([]),
    publish_tier: z
      .enum(['review_candidate', 'support_candidate', 'archive'])
      .optional()
      .default('archive'),
    canonical_cluster: z.string().optional(),
    canonical_slug: z.string().optional(),
    review_status: z
      .enum(['pipeline_draft', 'pending_source_review', 'source_verified', 'ca_reviewed', 'needs_source_update'])
      .optional()
      .default('pipeline_draft'),
    source_confidence: z
      .enum(['high', 'medium', 'low', 'needs_source_verification'])
      .optional()
      .default('needs_source_verification'),
    source_review_required: z.boolean().optional().default(true),
    quality_notes: z.string().optional(),
    noindex: z.boolean().optional().default(true),
    lead_capture: z
      .enum(['consolidation_report', 'audit_checker', 'itr3_review', 'notice_help'])
      .optional()
      .default('consolidation_report'),
    hub: z.enum(['fno-tax', 'fno-loss', 'fno-tax-audit', 'fno-turnover', 'itr-3', 'tools', 'general']).optional().default('general'),
    word_count: z.number().optional(),
    draft: z.boolean().optional().default(true),
    alt_titles: z.array(z.string()).optional().default([]),
    reviewer_credential: z.string().optional(),
    reviewer_url: z.string().url().optional(),
  }),
});

export const collections = { articles };
