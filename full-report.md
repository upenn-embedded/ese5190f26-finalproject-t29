---
layout: default
title: Yellow Duck Robot — Full Project Report
permalink: /full-report.html
---

[← Back to the project showcase](./index.html) · [README on GitHub](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/README.md)

{% include_relative README.md %}

<script type="module">
  const blocks = document.querySelectorAll('code.language-mermaid, pre.mermaid');
  if (blocks.length) {
    try {
      const { default: mermaid } = await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
      mermaid.initialize({startOnLoad:false, securityLevel:'strict', theme:'neutral'});
      const nodes = [];
      blocks.forEach(block => {
        const pre = document.createElement('pre');
        pre.className = 'mermaid';
        pre.textContent = block.textContent;
        const source = block.closest('pre') || block;
        source.replaceWith(pre);
        nodes.push(pre);
      });
      await mermaid.run({nodes});
    } catch (error) { console.warn('Mermaid rendering unavailable:', error); }
  }
</script>
