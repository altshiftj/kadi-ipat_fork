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
    errors: Array,
    rows: {
      type: Number,
      default: 5
    },
    preview: {
      type: Boolean,
      default: true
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
                  :class="{'has-error': errors.length > 0}"
                  v-model="inputModel">
        </textarea>
        <div v-for="error in errors" class="invalid-feedback">{$ error $}</div>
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
          Preview markdown
        </collapse-item>

        <div class="collapse mt-2" :id="id + '-preview'">
          <markdown-field :input="input" :card-view="true"></markdown-field>
        </div>
      </div>
    </div>
  `
});
