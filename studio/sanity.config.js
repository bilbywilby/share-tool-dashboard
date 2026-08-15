"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
var sanity_1 = require("sanity");
var desk_1 = require("sanity/desk");
var vision_1 = require("@sanity/vision");
var schemas_1 = require("./schemas");
exports.default = (0, sanity_1.defineConfig)({
    name: 'share-tool-dashboard-studio',
    title: 'Share-Tool Dashboard Studio',
    projectId: process.env.SANITY_STUDIO_PROJECT_ID || 'demo-project-id',
    dataset: process.env.SANITY_STUDIO_DATASET || 'production',
    plugins: [(0, desk_1.deskTool)(), (0, vision_1.visionTool)()],
    schema: { types: schemas_1.schemaTypes },
});
