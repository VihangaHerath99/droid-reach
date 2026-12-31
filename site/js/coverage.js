// Share of devices a minSdk reaches, for one source at a time.

/** `other` is share with no known API level: never counted as covered. Null when there is no data. */
export function coverage(versions, minSdk, other = 0) {
  if (!versions) return null;
  const covered = versions.filter((v) => v.api >= minSdk).reduce((sum, v) => sum + v.share, 0);
  return { covered: Math.round(covered * 100) / 100, unclassified: other };
}
