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
    }
  },
  watch: {
    input: function() {
      this.render();
    }
  },
  mounted: function() {
    console.log(this.includeResult)
    this.md = markdownit().use(markdownitFootnote).use(markdownitSub).use(markdownitSup);
    this.md.renderer.rules.table_open = () => '<table class="table table-striped">';
    this.md.renderer.rules.link_open = (tokens, idx) => {
      let token = tokens[idx];
      let result = '<a';
      token.attrs.push(['style', 'color: #1e8cbe']);
      token.attrs.forEach(attr => result += ` ${attr[0]}="${attr[1]}"`);
      return result + '>';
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
