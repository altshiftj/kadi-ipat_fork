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
    <slot :items="items" :total="total"></slot>

    <em class="text-muted" v-if="initialized && total === 0">{{ placeholder }}</em>
    <i class="fas fa-circle-notch fa-spin" v-if="!initialized"></i>

    <div class="row align-items-end">
      <div class="col-lg-8">
        <dynamic-pagination class="mt-4"
                            :endpoint="endpoint"
                            :args="{_internal: true}"
                            :total="total"
                            :per-page="perPage"
                            @update-data="updateData"
                            ref="pagination"
                            v-show="total > perPage">
        </dynamic-pagination>
      </div>
      <div class="col-lg-4">
        <slot name="additional"></slot>
      </div>
    </div>
  </div>
</template>

<script>
  export default {
    data: function() {
      return {
        items: [],
        total: 0,
        initialized: false
      }
    },
    props: {
      endpoint: String,
      placeholder: {
        type: String,
        default: 'No data.'
      },
      perPage: {
        type: Number,
        default: 10
      }
    },
    methods: {
      updateData: function(data) {
        this.initialized = true;
        this.items = data.items;
        this.total = data._pagination.total_items;
      },
      update: function() {
        this.$refs.pagination.updateData();
      }
    }
  }
</script>
