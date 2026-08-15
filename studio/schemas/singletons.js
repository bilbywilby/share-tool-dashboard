export default [
  {
    name: 'settings',
    title: 'Site Settings',
    type: 'document',
    singleton: true,
    fields: [
      { name: 'siteTitle', type: 'string', validation: (Rule) => Rule.required() },
      { name: 'siteDescription', type: 'text', rows: 3 },
      { name: 'logo', type: 'image', options: { hotspot: true } },
    ],
  },
];
