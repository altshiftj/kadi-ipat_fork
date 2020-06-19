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
    <input id="input"
           type="text"
           class="form-control form-control-sm"
           data-toggle="dropdown"
           placeholder="Quick search"
           v-model="query"
           @click="initialize">

    <div id="menu" class="dropdown-menu p-0">
      <div v-if="initialized">
        <small class="text-muted p-2" v-if="items.length === 0">No results.</small>
        <div v-for="(item, index) in items" v-else>
          <a class="dropdown-item p-2" :href="item.endpoint" style="white-space: normal;">
            <div v-html="item.content"></div>
          </a>
          <div class="dropdown-divider m-0" v-if="index < items.length - 1"></div>
        </div>
      </div>
      <i class="fas fa-circle-notch fa-spin text-muted p-2" v-if="!initialized"></i>
    </div>
  </div>
</template>

<style lang="scss" scoped>
#input, #menu {
  width: 200px;

  @media (min-width: 1200px) {
    width: 300px;
  }
}
</style>

<script>
export default {
  data: function() {
    return {
      query: '',
      items: [],
      timeoutHandle: null,
      initialized: false
    }
  },
  props: {
    endpoint: String
  },
  methods: {
    initialize: function() {
      if (!this.initialized) {
        this.search();
      }
    },
    search: function() {
      if (this.timeoutHandle !== null) {
        clearTimeout(this.timeoutHandle);
      }

      this.timeoutHandle = setTimeout(() => {
        $.ajax(`${this.endpoint}?query=${this.query}`)
        .done(data => {
          this.items = data;
          this.initialized = true;
        });
      }, 500);
    }
  },
  watch: {
    query: function() {
      this.search();
    }
  }
};
</script>
