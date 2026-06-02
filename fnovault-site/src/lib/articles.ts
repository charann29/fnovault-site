import type { CollectionEntry } from 'astro:content';

export function isPromotedArticle(article: CollectionEntry<'articles'>) {
  return article.data.review_status === 'source_verified' || article.data.review_status === 'ca_reviewed';
}

// All articles render to a static route once they have noindex: false. The
// per-article frontmatter still controls `noindex` for the meta tag, so the
// editorial board can keep individual pages out of search if needed. The
// verification pill in the top-right is only shown for source_verified /
// ca_reviewed articles (see BaseLayout `verified` prop), so non-verified
// articles publish honestly without a false label.
export function publishedArticles(articles: CollectionEntry<'articles'>[]) {
  return articles.filter((a) => a.data.noindex === false);
}

// Visible-in-hub-lists keeps the curated cross-link surface (hub pages,
// related articles) restricted to source_verified for now. Hub pages still
// pull from this set so we do not flood readers with unreviewed material.
export function visibleArticles(articles: CollectionEntry<'articles'>[]) {
  return articles.filter(isPromotedArticle);
}

export function articlesForHub(
  articles: CollectionEntry<'articles'>[],
  hub: string,
) {
  return visibleArticles(articles)
    .filter((a) => a.data.hub === hub)
    .sort((a, b) => (b.data.updated ?? '').localeCompare(a.data.updated ?? ''));
}

interface HubMeta {
  url: string;            // absolute URL of the hub page, e.g. https://fnotax.com/fno-tax/
  hub: string;            // hub slug, e.g. "fno-tax"
  name: string;           // hub display name
  description: string;
  breadcrumbLabel: string;
}

/**
 * Build CollectionPage + ItemList JSON-LD for a hub page.
 * Lets Google understand /fno-tax/ as a topical hub indexing N child guides
 * rather than just a flat Article. Strengthens topical-authority signal.
 */
export function hubCollectionSchema(
  articles: CollectionEntry<'articles'>[],
  meta: HubMeta,
  siteOrigin = 'https://fnotax.com',
) {
  const items = articlesForHub(articles, meta.hub);
  const itemListElement = items.map((a, i) => ({
    '@type': 'ListItem',
    position: i + 1,
    url: `${siteOrigin}/articles/${a.slug}/`,
    name: a.data.title,
  }));

  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    '@id': `${meta.url}#collection`,
    url: meta.url,
    name: meta.name,
    description: meta.description,
    inLanguage: 'en-IN',
    isPartOf: { '@id': `${siteOrigin}/#website` },
    breadcrumb: {
      '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Home', item: `${siteOrigin}/` },
        { '@type': 'ListItem', position: 2, name: meta.breadcrumbLabel, item: meta.url },
      ],
    },
    mainEntity: {
      '@type': 'ItemList',
      name: `${meta.name} — article index`,
      numberOfItems: itemListElement.length,
      itemListElement,
    },
  };
}
