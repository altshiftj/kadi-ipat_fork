Vue.component('markdown-field', {
  data: function() {
    return {
      md: null,
      renderedMD: ''
    }
  },
  props: {
    input: String,
    includeResult: {
      type: Boolean,
      default: false
    },
    id: {
      type: String,
      default: 'rendered_md'
    },
    name: {
      type: String,
      default: 'rendered_md'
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
  },
  template: `
    <div>
      <div class="card">
        <div class="card-body">
          <span v-html="renderedMD"></span>
        </div>
      </div>
      <textarea :id="id"
                :name="name"
                class="form-control hidden"
                readonly="readonly"
                v-if="includeResult"
                v-html="renderedMD">
      </textarea>
    </div>
  `
});
