import type { CollectionEntry } from 'astro:content';

export function isPromotedArticle(article: CollectionEntry<'articles'>) {
  return article.data.review_status === 'source_verified' || article.data.review_status === 'ca_reviewed';
}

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
