/* Copyright 2021 Karlsruhe Institute of Technology
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

import ExtrasSearch from 'scripts/lib/components/ExtrasSearch.vue';

new Vue({
  el: '#vm',
  components: {
    ExtrasSearch,
  },
  data: {
    newRecordEndpoint: kadi.js_resources.new_record_endpoint,
    extrasSearchEnabled: kadi.js_resources.extras_search_enabled,
    perPage: kadi.js_resources.per_page,
    hidePublic: kadi.js_resources.hide_public,
  },
  methods: {
    submitForm() {
      this.$nextTick(() => this.$refs.form.submit());
    },
    selectTemplate(template) {
      this.newRecordEndpoint = `${kadi.js_resources.new_record_endpoint}?template=${template.id}`;
    },
    unselectTemplate() {
      this.newRecordEndpoint = kadi.js_resources.new_record_endpoint;
    },
  },
});
