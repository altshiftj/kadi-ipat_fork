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
    <div ref="items">
      <div class="form-group" v-for="item in items">
        <div class="row">
          <div class="col-md-11">
            <slot name="main" v-bind:item="item"></slot>
          </div>

          <div class="col-md-1 text-md-right mt-2 mt-md-0">
            <div class="row h-100 align-items-center">
              <div class="col-6">
                <i class="fa fa-sort sort-handle text-primary" v-if="sortable"></i>
              </div>

              <div class="col-6 d-flex d-md-block justify-content-end" :class="{'offset-3': !sortable}">
                <button type="button" class="btn btn-link text-muted p-0" @click="removeField(item)">
                  <i class="fa fa-times"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-md-3">
        <button type="button" class="btn btn-link text-muted p-0 mb-4" @click="addField">
          <i class="fa fa-plus-square"></i>
          {{ label }}
        </button>
      </div>

      <div class="col-md-9">
        <slot name="additional"></slot>
      </div>
    </div>
  </div>
</template>

<script>
import Sortable from 'sortablejs';

export default {
  props: {
    items: Array,
    label: {
      type: String,
      default: 'Add field'
    },
    sortable: {
      type: Boolean,
      default: false
    }
  },
  methods: {
    addField: function() {
      this.$emit('add-field');
    },
    removeField: function(item) {
      this.$emit('remove-field', item);
    }
  },
  mounted: function() {
    if (this.sortable) {
      new Sortable(this.$refs.items, {
        animation: 150,
        handle: '.sort-handle'
      });
    }
  }
};
</script>
