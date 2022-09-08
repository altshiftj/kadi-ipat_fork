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
    <div v-if="latestRevision">
      <div class="row align-items-center">
        <div class="col-md-6 text-muted mb-2 mb-md-0">
          <i class="fa-solid fa-circle-info"></i>
          <span v-if="compareLatest_">{{ $t('Comparing to latest revision') }}</span>
          <span v-else>{{ $t('Comparing to previous revision') }}</span>
        </div>
        <div class="col-md-6 d-md-flex justify-content-end">
          <button class="btn btn-sm btn-light" @click="toggleComparison">
            <i class="fa-solid fa-repeat"></i>
            <span v-if="compareLatest_">{{ $t('Compare to previous revision') }}</span>
            <span v-else>{{ $t('Compare to latest revision') }}</span>
          </button>
        </div>
      </div>
      <hr>
    </div>
    <div v-if="!loading">
      <!-- If we don't have a link to the object itself, we probably don't care about the ID anyways. -->
      <div class="row mb-2" v-if="revision._links.view_object">
        <span class="col-md-3">{{ $t('Object ID') }}</span>
        <a class="col-md-9" :href="revision._links.view_object">
          <strong>{{ revision.object_id }}</strong>
        </a>
      </div>
      <div class="row">
        <strong class="col-md-3">{{ $t('Revision ID') }}</strong>
        <span class="col-md-9">{{ revision.id }}</span>
      </div>
      <div class="row mt-2">
        <strong class="col-md-3">{{ $t('User') }}</strong>
        <identity-popover class="col-md-9" :user="revision.revision.user"></identity-popover>
      </div>
      <div class="row mt-2">
        <strong class="col-md-3">{{ $t('Timestamp') }}</strong>
        <div class="col-md-9">
          <local-timestamp :timestamp="revision.revision.timestamp"></local-timestamp>
          <br>
          <small class="text-muted">
            (<from-now :timestamp="revision.revision.timestamp"></from-now>)
          </small>
        </div>
      </div>
      <hr>
      <div v-for="(value, prop, index) in revision.data" :key="prop">
        <!-- First line, containing the property and either the unchanged value or the potential previous value. -->
        <div class="row">
          <span class="col-md-3">
            <strong>{{ revisionProp(prop) }}</strong>
          </span>
          <!-- Unchanged value. -->
          <div class="col-md-9" v-if="!revision.diff[prop]">
            <pre class="mb-1" v-if="value !== null">{{ revisionValue(value) }}</pre>
            <pre class="text-muted" v-else><em>null</em></pre>
          </div>
          <!-- Potential previous value. -->
          <div class="col-md-9" v-if="revision.diff[prop]">
            <div class="crossed diff-delete">
              <pre class="mb-1" v-if="revision.diff[prop]['prev'] !== null"><!--
             -->{{ revisionValue(revision.diff[prop]['prev']) }}<!--
           --></pre>
              <pre class="text-muted mb-1" v-else><em>null</em></pre>
            </div>
          </div>
        </div>
        <!-- Second line, containing the potential new value. -->
        <div class="row" v-if="revision.diff[prop]">
          <div class="col-md-9 offset-md-3">
            <div class="diff-add">
              <pre class="mb-1" v-if="revision.diff[prop]['new'] !== null"><!--
             -->{{ revisionValue(revision.diff[prop]['new']) }}<!--
           --></pre>
              <pre class="text-muted mb-1" v-else><em>null</em></pre>
            </div>
          </div>
        </div>
        <br v-if="index < Object.keys(revision.data).length - 1">
      </div>
    </div>
    <i class="fa-solid fa-circle-notch fa-spin" v-if="loading"></i>
  </div>
</template>

<style scoped>
.diff-add {
  background-color: #ecfdf0;
}

.diff-delete {
  background-color: #fbe9eb;
}
</style>

<script>
export default {
  data() {
    return {
      revision: null,
      loading: true,
      compareLatest_: this.compareLatest,
    };
  },
  props: {
    endpoint: String,
    latestRevision: {
      type: Number,
      default: null,
    },
    compareLatest: {
      type: Boolean,
      default: false,
    },
  },
  methods: {
    revisionProp(prop) {
      // Return a slightly more readable property value.
      return kadi.utils.capitalize(prop).split('_').join(' ');
    },
    revisionValue(value) {
      // Visualize an empty string using two double quotes.
      return value === '' ? '""' : value;
    },
    loadRevision() {
      this.loading = true;

      const config = {};
      if (this.compareLatest_ && this.latestRevision) {
        config.params = {revision: this.latestRevision};
      }

      axios.get(this.endpoint, config)
        .then((response) => {
          this.revision = response.data;
          this.loading = false;
        })
        .catch((error) => kadi.alerts.danger($t('Error loading revision.'), {request: error.request}));
    },
    toggleComparison() {
      this.compareLatest_ = !this.compareLatest_;
      this.loadRevision();
    },
  },
  mounted() {
    this.loadRevision();
  },
};
</script>
