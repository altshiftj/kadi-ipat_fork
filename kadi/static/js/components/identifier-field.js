Vue.component('identifier-field', {
  data: function() {
    return {
      editIdentifier: false,
      identifier: ''
    }
  },
  props: {
    input: String,
    label: String,
    id: String,
    name: String,
    errors: Array,
    maxLength: Number,
    initialValue: String,
    description: {
      type: String,
      default: ''
    }
  },
  methods: {
    toggleEdit: function() {
      this.editIdentifier = !this.editIdentifier;
      if (!this.editIdentifier) {
        this.identifier = this.generateIdentifier(this.input);
      }
    },
    generateIdentifier: function(input) {
      let value = input.replace(/[^a-zA-Z0-9-_ ]+/g, '');
      value = value.replace(/[ ]+/g, '-');
      value = value.toLowerCase();
      value = value.substr(0, this.maxLength);
      return value;
    }
  },
  watch: {
    input: function() {
      if (!this.editIdentifier) {
        this.identifier = this.generateIdentifier(this.input);
      }
    },

    identifier: function() {
      const pos = this.$refs.identifier.selectionStart;
      const identifier = this.generateIdentifier(this.identifier);

      if (this.identifier !== identifier) {
        // This prevents the cursor always jumping to the end of the input.
        this.$nextTick(() => this.$refs.identifier.selectionEnd = pos);
      }
      this.identifier = identifier;
    }
  },
  mounted: function() {
    if (this.initialValue !== '') {
      this.editIdentifier = true;
    }
    this.identifier = this.initialValue;
  },
  template: `
    <div class="form-group row required">
      <label class="col-lg-1 col-form-label col-form-label-sm" :for="id">{$ label $}</label>
      <div class="col-lg-11">
        <div class="input-group input-group-sm">
          <input :id="id"
                 :name="name"
                 required="required"
                 v-model="identifier"
                 class="form-control required"
                 :class="{'has-error': errors.length > 0}"
                 :readonly="!editIdentifier"
                 ref="identifier">
          <span class="input-group-append">
            <button
                class="input-group-text btn"
                type="button"
                :class="{'has-error': errors.length > 0}"
                @click="toggleEdit">
              <i class="fa fa-edit" v-if="!editIdentifier"></i>
              <i class="fa fa-undo" v-if="editIdentifier"></i>
            </button>
          </span>
        </div>
        <div v-for="error in errors" class="invalid-feedback">{$ error $}</div>
        <small class="form-text text-muted" v-if="description && errors.length === 0">{$ description $}</small>
      </div>
    </div>
  `
});
