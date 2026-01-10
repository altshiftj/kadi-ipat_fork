<!-- Copyright 2025 Karlsruhe Institute of Technology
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
  <div class="card">
    <div class="card-header py-2 d-flex justify-content-between align-items-center">
      {{ title }}
      <button v-if="input || prevInput" type="button" class="close text-default" @click="clearInput">
        <i class="fa-solid fa-xmark fa-xs"></i>
      </button>
    </div>
    <div class="card-body p-3">
      <div class="input-group input-group-sm" @keydown.enter="applyFilter">
        <input v-model="input" class="form-control" :placeholder="placeholder">
        <div class="input-group-append">
          <button type="button"
                  class="input-group-text btn btn-light"
                  :disabled="input.trim() === prevInput"
                  :title="$t('Execute search')"
                  @click="applyFilter">
            <i class="fa-solid fa-magnifying-glass"></i>
          </button>
        </div>
      </div>
    </div>
    <slot></slot>
  </div>
</template>

<script>
export default {
  props: {
    param: String,
    title: String,
    placeholder: {
      type: String,
      default: '',
    },
    initialValue: {
      type: String,
      default: null,
    },
  },
  emits: ['search'],
  data() {
    return {
      input: '',
      prevInput: '',
    };
  },
  mounted() {
    if (this.initialValue !== null) {
      this.input = this.initialValue;
      this.prevInput = this.initialValue;
      this.setSearchParam(this.initialValue);
    } else if (kadi.utils.hasSearchParam(this.param)) {
      const value = kadi.utils.getSearchParam(this.param);
      this.input = value;
      this.prevInput = value;
      this.setSearchParam(value);
    }
  },
  methods: {
    setSearchParam(value) {
      let url = null;

      if (value) {
        url = kadi.utils.setSearchParam(this.param, value);
      } else {
        url = kadi.utils.removeSearchParam(this.param);
      }

      kadi.utils.replaceState(url);
    },
    applyFilter() {
      const value = this.input.trim();
      this.input = value;

      if (value === this.prevInput) {
        return;
      }

      this.setSearchParam(value);
      this.$emit('search');
      this.prevInput = value;
    },
    clearInput() {
      if (!this.input && !this.prevInput) {
        return;
      }

      this.input = '';
      this.setSearchParam('');
      this.$emit('search');
      this.prevInput = '';
    },
  },
};
</script>
