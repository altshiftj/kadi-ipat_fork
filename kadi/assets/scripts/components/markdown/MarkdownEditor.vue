<template>
  <div>
    <div class="form-group mb-0">
      <label class="form-control-label" :for="id">{{ label }}</label>

      <textarea :id="id"
                :name="name"
                :rows="rows"
                class="form-control mono"
                :class="{'has-error': errors.length > 0}"
                @keydown.tab.prevent
                @keydown.tab="insertTab"
                v-model="inputModel"
                ref="textarea">
      </textarea>

      <div v-for="error in errors" class="invalid-feedback">{{ error }}</div>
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
        <markdown-preview :input="input" :card-view="true"></markdown-preview>
      </div>
    </div>
  </div>
</template>

<script>
export default {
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
  methods: {
    insertTab: function() {
      const textarea = this.$refs.textarea;
      const start = textarea.selectionStart;
      const end = textarea.selectionEnd;

      this.inputModel = `${this.inputModel.substring(0, start)}\t${this.inputModel.substring(end)}`;
      // Move the cursor to the correct location.
      this.$nextTick(() => textarea.selectionEnd = start + 1);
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
  }
};
</script>
