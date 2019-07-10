Vue.component('extra-fields', {
  props: {
    extras: Array,
    minFields: {
      type: Number,
      default: 3
    }
  },
  methods: {
    disableField: function(extra) {
      this.$emit('toggle-field', extra);
    },
    hasEmptyField: function() {
      for (let extra of this.extras.slice()) {
        if (this.isEmpty(extra)) {
          return true;
        }
      }
      return false;
    },
    isEmpty: function(extra) {
      if (extra.key.value.trim() === '' && extra.value.value.trim() === '') {
        return true;
      }
      return false;
    }
  },
  watch: {
    extras: {
      deep: true,
      handler() {
        while (this.extras.length < this.minFields) {
          this.$emit('add-field');
        }

        if (this.hasEmptyField()) {
          return;
        }
        this.$emit('add-field');
      }
    }
  },
  template: `
    <div>
      <label class="form-control-label">Extras</label>
      <div class="form-group" v-for="extra in extras">
        <div class="row">

          <div class="col-md-5">
            <div class="input-group">
              <div class="input-group-prepend">
                <span class="input-group-text">Key</span>
              </div>
              <input class="form-control"
                     type="text"
                     name="extra_key"
                     v-model="extra.key.value"
                     :class="{'has-error': extra.key.errors.length > 0, crossed: extra.disabled}"
                     :disabled="extra.disabled">
            </div>
          </div>

          <div :class="{'col-md-7': isEmpty(extra), 'col-md-6': !isEmpty(extra)}">
            <div class="input-group">
              <div class="input-group-prepend">
                <span class="input-group-text">Value</span>
              </div>
              <input class="form-control"
                     type="text"
                     name="extra_value"
                     v-model="extra.value.value"
                     :class="{'has-error': extra.value.errors.length > 0, crossed: extra.disabled}"
                     :disabled="extra.disabled">
            </div>
          </div>

          <div class="col-md-1" v-if="!isEmpty(extra)">
            <button type="button" class="btn btn-link text-muted" tabIndex="-1" @click="disableField(extra)">
              <i class="fa fa-times" v-if="!extra.disabled"></i>
              <i class="fa fa-undo" v-if="extra.disabled"></i>
            </button>
          </div>

        </div>
        <div class="invalid-feedback" v-for="error in extra.key.errors">{$ error $}</div>
        <div class="invalid-feedback" v-for="error in extra.value.errors">{$ error $}</div>
      </div>
    </div>
  `
});
