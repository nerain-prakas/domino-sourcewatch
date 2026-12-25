export function applicationSummary(requirements) {
  const unique = [...new Map(requirements.map(r => [r.id, r])).values()];
  const needingReview = unique.filter(r => r.status === 'needs_review');
  const status = ['unavailable', 'needs_review', 'unknown', 'rejected'].find(status => unique.some(r => r.status === status)) || 'confirmed';
  return { total: unique.length, needingReview, status };
}
