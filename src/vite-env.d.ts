/// <reference types="vite/client" />

declare module "*.pdf?url" {
  const src: string;
  export default src;
}

declare module "*.docx?url" {
  const src: string;
  export default src;
}