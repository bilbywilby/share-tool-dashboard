import { defineConfig } from 'sanity';
import { deskTool } from 'sanity/desk';
import { visionTool } from '@sanity/vision';
import { schemaTypes } from './schemas';

export default defineConfig({
  name: 'share-tool-dashboard-studio',
  title: 'Share-Tool Dashboard Studio',
  projectId: process.env.SANITY_STUDIO_PROJECT_ID || 'demo-project-id',
  dataset: process.env.SANITY_STUDIO_DATASET || 'production',
  plugins: [deskTool(), visionTool()],
  schema: { types: schemaTypes },
});
