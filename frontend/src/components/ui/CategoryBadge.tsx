import React from 'react';

interface CategoryBadgeProps {
  category: string;
}

export const CategoryBadge: React.FC<CategoryBadgeProps> = ({ category }) => {
  const styles = {
    Personal: 'bg-blue-50 text-blue-700 border-blue-200',
    Financial: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    Confidential: 'bg-purple-50 text-purple-700 border-purple-200',
    Other: 'bg-slate-100 text-slate-700 border-slate-200',
  }[category] || 'bg-slate-100 text-slate-700 border-slate-200';

  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${styles}`}>
      {category}
    </span>
  );
};
