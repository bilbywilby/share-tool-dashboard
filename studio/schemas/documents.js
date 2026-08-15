export default [
  {
    name: 'post',
    title: 'Blog Post',
    type: 'document',
    fields: [
      { name: 'title', type: 'string', validation: (Rule) => Rule.required() },
      { name: 'slug', type: 'slug', options: { source: 'title', maxLength: 96 } },
      { name: 'content', type: 'array', of: [{ type: 'block' }] },
      { name: 'publishedAt', type: 'datetime' },
    ],
  },
  {
    name: 'author',
    title: 'Author',
    type: 'document',
    fields: [
      { name: 'name', type: 'string', validation: (Rule) => Rule.required() },
      { name: 'bio', type: 'text', rows: 3 },
      { name: 'avatar', type: 'image', options: { hotspot: true } },
    ],
  },
  {
    name: 'category',
    title: 'Category',
    type: 'document',
    fields: [
      { name: 'title', type: 'string', validation: (Rule) => Rule.required() },
    ],
  },
];
