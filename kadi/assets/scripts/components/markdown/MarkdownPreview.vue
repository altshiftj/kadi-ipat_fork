<!-- Copyright 2020 Karlsruhe Institute of Technology
   -
   - Licensed under the Apache License, Version 2.0 (the "License");
   - you may not use this file except in compliance with the License.
   - You may obtain a copy of the License at
   -
   -     http://www.apache.org/licenses/LICENSE-2.0
   -
   - Unless required by applicable law or agreed to in writing, software
   - distributed under the License is distributed on an "AS IS" BASIS,
   - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   - See the License for the specific language governing permissions and
   - limitations under the License. -->

<template>
  <div>
    <div class="card" v-if="cardView">
      <div class="card-body">
        <span v-html="renderedMD"></span>
      </div>
    </div>

    <span v-html="renderedMD" v-if="!cardView"></span>
  </div>
</template>

<script>
import markdownit from 'markdown-it';
import markdownitFootnote from 'markdown-it-footnote';
import markdownitSub from 'markdown-it-sub';
import markdownitSup from 'markdown-it-sup';

export default {
  data: function() {
    return {
      md: null,
      renderedMD: ''
    }
  },
  props: {
    input: String,
    cardView: {
      type: Boolean,
      default: false
    }
  },
  methods: {
    render: function() {
      this.renderedMD = this.md.render(this.input);
    },
    renderToken(token, attrs=[], closingTag='>') {
      let result = '<' + token.tag;
      let tokenAttrs = token.attrs === null ? [] : token.attrs;
      tokenAttrs.concat(attrs).forEach(attr => result += ` ${attr[0]}="${attr[1]}"`);
      return result + closingTag;
    }
  },
  watch: {
    input: function() {
      this.render();
    }
  },
  mounted: function() {
    this.md = markdownit()
      .use(markdownitFootnote)
      .use(markdownitSub)
      .use(markdownitSup);

    // Customize some of the rendering rules.
    this.md.renderer.rules.table_open = (tokens, idx) => {
      return this.renderToken(tokens[idx], [['class', 'table table-striped']]);
    };
    this.md.renderer.rules.link_open = (tokens, idx) => {
      return this.renderToken(tokens[idx], [['style', 'color: #1e8cbe']]);
    };
    this.md.renderer.rules.image = (tokens, idx) => {
      return this.renderToken(tokens[idx], [['class', 'img-fluid']], '/>');
    };

    this.render();
  }
};
</script>
