Vue.component('markdown-editor', {
  data: function() {
    return {
      editIdentifier: false,
      identifier: ''
    }
  },
  props: {
    id: String,
    label: String,
    name: String,
    input: String,
    rows: {
      type: Number,
      default: 10
    },
    preview: {
      type: Boolean,
      default: true
    },
    includeResult: {
      type: Boolean,
      default: false
    },
    resultId: {
      type: String,
      default: 'rendered_md'
    },
    resultName: {
      type: String,
      default: 'rendered_md'
    }
  },
  computed: {
    inputModel: {
      get: function() {
        return this.input;
      },
      set: function(value) {
        this.$emit('update:input', value);
      }
    }
  },
  template: `
    <div>
      <div class="form-group mb-0">
        <label class="form-control-label" :for="id">{$ label $}</label>
        <textarea :id="id"
                  :name="name"
                  :rows="rows"
                  class="form-control mono"
                  v-model="inputModel">
        </textarea>
        <div class="d-flex justify-content-between">
          <small class="form-text text-muted">This field supports Markdown syntax.</small>
          <markdown-popover class="mt-2"></markdown-popover>
        </div>
      </div>

      <div class="mb-4" v-if="preview">
        <collapse-item :id="id + '-preview'"
                       :collapsed="true"
                       @collapse-item="$('#' + $event).collapse('toggle')"
                       class="text-muted">
          Preview
        </collapse-item>

        <div class="collapse mt-2" :id="id + '-preview'">
          <markdown-field :input="input"
                          :include-result="includeResult"
                          :result-id="resultId"
                          :result-name="resultName"
                          :card-view="true">
          </markdown-field>
        </div>
      </div>
    </div>
  `
});
