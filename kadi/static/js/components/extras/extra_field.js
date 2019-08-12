Vue.component('extra-field', {
  data: function() {
    return {
      showUnit: false
    }
  },
  props: {
    // Mutating attributes of a prop is generally discouraged, but much easier in this case.
    extra: Object
  },
  methods: {
    changeType: function() {
      if (this.extra.prevType === 'bool' || this.extra.type.value === 'bool') {
        this.extra.value.value = '';
      }
      this.extra.prevType = this.extra.type.value;
    },
    toggleUnit: function(show) {
      this.showUnit = show;
      if (!this.showUnit) {
        this.extra.unit.value = '';
      }
    },
    toInt: function(value) {
      return value.replace(/[^0-9]+/g, '');
    },
    toFloat: function(value) {
      value = value.replace(/[^0-9.]+/g, '');
      const index = value.indexOf('.') + 1;
      return value.substr(0, index) + value.slice(index).replace(/\./g, '');
    }
  },
  watch: {
    extra: {
      handler: function() {
        if (this.extra.type.value === 'int') {
          this.extra.value.value = this.toInt(this.extra.value.value);
        } else if (this.extra.type.value === 'float') {
          this.extra.value.value = this.toFloat(this.extra.value.value);
        }

        if (this.extra.unit.value) {
          this.showUnit = true;
        } else {
          this.showUnit = false;
        }
      },
      deep: true
    }
  },
  mounted: function() {
    if (this.extra.unit.value) {
      this.showUnit = true;
    } else {
      this.showUnit = false;
    }
  },
  template: `
    <div>
        <div class="row">
          <div class="col-lg-4">
            <div class="input-group input-group-sm">
              <div class="input-group-prepend">
                <span class="input-group-text">Key</span>
              </div>
              <input name="extra_key"
                     type="text"
                     class="form-control"
                     v-model="extra.key.value"
                     :class="{'has-error': extra.key.errors.length > 0}">
            </div>
          </div>

          <div :class="{'col-lg-4': showUnit, 'col-lg-6': !showUnit}">
            <div class="input-group input-group-sm">
              <div class="input-group-prepend">
                <span class="input-group-text">Value</span>
              </div>

              <input name="extra_value"
                     type="text"
                     class="form-control"
                     v-model="extra.value.value"
                     :class="{'has-error': extra.value.errors.length > 0}"
                     v-if="extra.type.value !== 'bool'">

              <div class="input-group-append" v-if="['int', 'float'].includes(extra.type.value) && !showUnit">
                <button type="button" class="btn btn-light text-muted" @click="toggleUnit(true)">
                  <i class="fa fa-plus"></i>
                </button>
              </div>

              <select name="extra_value"
                      class="custom-select"
                      v-model="extra.value.value"
                      :class="{'has-error': extra.value.errors.length > 0}"
                      v-if="extra.type.value === 'bool'">
                <option value=""></option>
                <option value="true">True</option>
                <option value="false">False</option>
              </select>

            </div>
          </div>

          <div class="col-lg-2" v-show="showUnit">
            <div class="input-group input-group-sm">
              <div class="input-group-prepend">
                <span class="input-group-text">Unit</span>
              </div>
              <input name="extra_unit"
                     type="text"
                     class="form-control"
                     v-model="extra.unit.value">

              <div class="input-group-append">
                <button type="button" class="btn btn-light text-muted" @click="toggleUnit(false)">
                  <i class="fa fa-times"></i>
                </button>
              </div>
            </div>
          </div>

          <div class="col-lg-2">
            <select name="extra_type"
                    class="custom-select custom-select-sm"
                    v-model="extra.type.value"
                    :class="{'has-error': extra.type.errors.length > 0}"
                    @change="changeType">
              <option value="str">String</option>
              <option value="int">Integer</option>
              <option value="float">Float</option>
              <option value="bool">Boolean</option>
            </select>
          </div>
        </div>

      <div class="invalid-feedback" v-for="error in extra.key.errors">{$ error $}</div>
      <div class="invalid-feedback" v-for="error in extra.value.errors">{$ error $}</div>
      <div class="invalid-feedback" v-for="error in extra.unit.errors">{$ error $}</div>
      <div class="invalid-feedback" v-for="error in extra.type.errors">{$ error $}</div>
    </div>
  `
});
