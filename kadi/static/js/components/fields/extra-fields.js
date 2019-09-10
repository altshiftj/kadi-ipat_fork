Vue.component('extra-fields', {
  props: {
    label: String,
    extras: Array
  },
  methods: {
    addField: function(key='', value='', unit='', type='str') {
      let extra = {
        key: {value: key, errors: []},
        value: {value: value, errors: []},
        unit: {value: unit, errors: []},
        type: {value: type, errors: []}
      };

      this.$emit('add-field', extra);
    }
  },
  template: `
    <div>
      <label class="form-control-label">{$ label $}</label>
      <multi-field :items="extras"
                   :sortable="true"
                   @add-field="addField"
                   @remove-field="$emit('remove-field', $event)">

        <template v-slot:main="props">
          <extra-field :extra="props.item"></extra-field>
        </template>

        <template v-slot:additional>
          <slot name="additional"></slot>
        </template>

      </multi-field>
    </div>
  `
});
