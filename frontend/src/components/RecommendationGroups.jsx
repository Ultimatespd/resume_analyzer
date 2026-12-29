const CATEGORIES = [
  ['missing_keywords', 'Missing keywords'],
  ['skill_gap', 'Skill gaps'],
  ['phrasing', 'Phrasing'],
  ['formatting', 'Formatting'],
]

export default function RecommendationGroups({ recommendations }) {
  const groups = CATEGORIES.map(([category, label]) => ({
    category,
    label,
    items: recommendations.filter((item) => item.category === category),
  })).filter((group) => group.items.length > 0)

  return (
    <div className="wrap recommendations">
      <h3>Recommendations</h3>
      {groups.map(({ category, label, items }) => (
        <section key={category} className="recommendation-group">
          <h4>{label}</h4>
          <ul>
            {items.map(({ text }, index) => (
              <li key={index}>{text}</li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  )
}
