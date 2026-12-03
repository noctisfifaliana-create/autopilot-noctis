const CJK = /[\u4e00-\u9fff]/

/**
 * Chinese backend error details often interpolate a runtime value after a
 * static prefix, e.g. ``获取失败: timeout``. Catalogs store the static part with
 * the ``{{error}}`` placeholder, so the prefix can be translated while the raw
 * value is preserved verbatim. Returns null when there is no translatable
 * Chinese prefix (a plain message, a user title, or an English string).
 */
export function detailTemplate(raw: string): { key: string; error: string } | null {
  const split = raw.indexOf(': ')
  if (split <= 0) return null
  const prefix = raw.slice(0, split)
  if (!CJK.test(prefix)) return null
  return { key: `${raw.slice(0, split + 2)}{{error}}`, error: raw.slice(split + 2) }
}
