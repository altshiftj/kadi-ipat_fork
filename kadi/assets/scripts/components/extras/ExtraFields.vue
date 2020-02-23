<!-- Copyright 2020 Karlsruhe Institute of Technology
   -
   - Licensed under the Apache License, Version 2.0 (the "License");
   - you may not use this file except in compliance with the License.
   - You may obtain a copy of the License at
   -
   -     http://www.apache.org/licenses/LICENSE-2.0
   -
   - Unless required by applicable law or agreed to in writing, software
   - distributed under the License is distributed on an "AS IS" BASIS,
   - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   - See the License for the specific language governing permissions and
   - limitations under the License. -->

<template>
  <div>
    <label class="form-control-label">{{ label }}</label>

    <multi-field :items="extras" :sortable="true" @add-field="addField" @remove-field="$emit('remove-field', $event)">
      <template v-slot:main="props">
        <extra-field :extra="props.item"></extra-field>
      </template>

      <template v-slot:additional>
        <slot name="additional"></slot>
      </template>
    </multi-field>
  </div>
</template>

<script>
export default {
  props: {
    label: String,
    extras: Array
  },
  methods: {
    addField: function(key='', value='', unit='', type='str') {
      // Make sure to convert possible null values beforehand, as some bound inputs won't update correctly otherwise.
      let extra = {
        key: {value: key, errors: []},
        value: {value: value === null ? '' : value, errors: []},
        unit: {value: unit === null ? '' : unit, errors: []},
        type: {value: type, errors: []}
      };

      this.$emit('add-field', extra);
    }
  }
};
</script>
