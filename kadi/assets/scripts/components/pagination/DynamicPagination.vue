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
    <pagination-control :total="total" :per-page="perPage" @update-page="updatePage" ref="pagination">
      <i class="fas fa-circle-notch fa-spin ml-4 align-self-center" v-if="loading"></i>
    </pagination-control>
  </div>
</template>

<script>
export default {
  data() {
    return {
      page: 1,
      loading: false,
      timeoutHandle: null,
    };
  },
  props: {
    endpoint: String,
    total: Number,
    args: {
      type: Object,
      default: () => ({}),
    },
    perPage: {
      type: Number,
      default: 10,
    },
  },
  watch: {
    endpoint() {
      // If the endpoint changes, we manually set the current page to 1 again and force an update.
      this.$refs.pagination.updatePage(1, true);
    },
  },
  methods: {
    updatePage(page) {
      this.page = page;
      this.updateData();
    },
    updateData() {
      this.loading = true;

      if (this.timeoutHandle !== null) {
        clearTimeout(this.timeoutHandle);
      }

      this.timeoutHandle = setTimeout(() => {
        $.ajax({
          url: this.endpoint,
          data: {
            page: this.page,
            per_page: this.perPage,
            ...this.args,
          },
        })
          .done((data) => this.$emit('update-data', data))
          .fail((xhr) => kadi.alert('Error loading data.', {xhr, scrollTo: false}))
          .always(() => this.loading = false);
      }, 500);
    },
  },
  mounted() {
    this.updateData();
  },
};
</script>
