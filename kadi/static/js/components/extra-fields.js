Vue.component('extra-fields', {
  props: {
    extras: Array,
    resetState: Boolean
  },
  methods: {
    addField: function() {
      const field = {
        key: {value: '', errors: []},
        value: {value: '', errors: []},
        type:  {value: 'str', errors: []},
        prevType: null
      }
      this.$emit('add-field', field);
    },
    removeField: function(extra) {
      this.$emit('remove-field', extra);
    },
    changeType: function(extra) {
      if (extra.prevType === 'bool' || extra.type.value === 'bool') {
        extra.value.value = '';
      }
      extra.prevType = extra.type.value;
    }
  },
  computed: {
    commonAttrs: function() {
      return {
        ':class': "{'has-error': props.item.value.errors.length > 0}",
        'name': 'extra_value'
      }
    }
  },
  template: `
    <div>
      <multi-field :items="extras"
                   :sortable="true"
                   :min-fields="3"
                   :reset-state="resetState"
                   @add-field="addField"
                   @remove-field="removeField">

        <template v-slot:main="props">

          <div class="row">
            <div class="col-lg-5">
              <div class="input-group input-group-sm">
                <div class="input-group-prepend">
                  <span class="input-group-text">Key</span>
                </div>
                <input class="form-control"
                       type="text"
                       name="extra_key"
                       v-model="props.item.key.value"
                       :class="{'has-error': props.item.key.errors.length > 0}">
              </div>
            </div>

            <div class="col-lg-5">
              <div class="input-group input-group-sm">
                <div class="input-group-prepend">
                  <span class="input-group-text">Value</span>
                </div>

                <input name="extra_value"
                       class="form-control"
                       v-model="props.item.value.value"
                       v-if="props.item.type.value !== 'bool'"
                       :class="{'has-error': props.item.value.errors.length > 0}"
                       type="text">

                <select name="extra_value"
                        class="custom-select"
                        v-model="props.item.value.value"
                        v-if="props.item.type.value === 'bool'"
                        :class="{'has-error': props.item.value.errors.length > 0}">
                  <option value=""></option>
                  <option value="true">True</option>
                  <option value="false">False</option>
                </select>

              </div>
            </div>

            <div class="col-lg-2">
              <select class="custom-select custom-select-sm"
                      name="type"
                      v-model="props.item.type.value"
                      :class="{'has-error': props.item.type.errors.length > 0}"
                      @change="changeType(props.item)">
                <option value="str">String</option>
                <option value="int">Integer</option>
                <option value="float">Float</option>
                <option value="bool">Boolean</option>
              </select>
            </div>
          </div>

        </template>

        <template v-slot:additional="props">
          <div class="invalid-feedback" v-for="error in props.item.key.errors">{$ error $}</div>
          <div class="invalid-feedback" v-for="error in props.item.value.errors">{$ error $}</div>
          <div class="invalid-feedback" v-for="error in props.item.type.errors">{$ error $}</div>
        </template>

        <template v-slot:side>
          <slot name="side"></slot>
        </template>

      </multi-field>
    </div>
  `
});
