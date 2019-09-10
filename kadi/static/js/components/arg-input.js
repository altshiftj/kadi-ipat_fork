Vue.component('arg-input', {
  props: {
    arg: Object,
    data: Object
  },
  computed: {
    valueInfo: function() {
      let defaultStr = this.arg.default;
      if (Array.isArray(this.arg.default)) {
        defaultStr = `[${this.arg.default.join(' ')}]`;
      }
      return `(${kadi.capitalize(this.arg.arg_type)}${this.arg.default ? '; default: ' + defaultStr : ''})`;
    }
  },
  template: `
    <div class="form-group row" :class="{'required': arg.required}">
      <div class="col-lg-2">
        <label :for="arg.name" class="col-form-label py-0">
          {$ arg.title $}
        </label>
        <br>
        <small class="text-muted">{$ valueInfo $}</small>
      </div>

      <div class="col-lg-10">
        <input type="text"
               class="form-control"
               :class="{'has-error': data.error}"
               :id="arg.name"
               :name="arg.name"
               :value="data.input || ''"
               :required="arg.required"
               v-if="!arg.one_of && arg.arg_type !== 'boolean'">

        <select class="custom-select"
                :class="{'has-error': data.error}"
                :id="arg.name"
                :name="arg.name"
                v-if="arg.one_of && arg.arg_type !== 'boolean'">
          <option v-for="value in arg.one_of"
                  :value="value"
                  :selected="data.input ? data.input === value : arg.default === value">
            {$ value $}
          </option>
        </select>

        <select class="custom-select"
                :class="{'has-error': data.error}"
                :id="arg.name"
                :name="arg.name"
                v-if="arg.arg_type === 'boolean'">
          <option value="true"
                  :selected="data.input ? data.input === 'true' : arg.default === 'true'">
            True
          </option>
          <option value="false"
                  :selected="data.input ? data.input === 'false' : arg.default === 'false'">
            False
          </option>
        </select>

        <div class="invalid-feedback">{$ data.error $}</div>
        <small class="form-text text-muted">{$ arg.description $}</small>
        <small class="form-text text-muted" v-if="arg.nargs > 1">
          {$ arg.nargs $} values required (values can be split using whitespace).
        </small>
        <small class="form-text text-muted" v-if="arg.nargs === -1">
          Arbitrary number of values allowed (values can be split using whitespace).
        </small>
      </div>
    </div>
  `
});

