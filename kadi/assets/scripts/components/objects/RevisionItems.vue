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
    <div v-for="revision in revisions">
      <p>
        <slot name="icon" v-bind:revision="revision">
          <span class="fa-stack" v-if="revision.revision.transaction_type === 'create'">
            <i class="fa fa-circle fa-stack-2x text-success"></i>
            <i class="fa fa-sm fa-plus fa-stack-1x text-white"></i>
          </span>

          <span v-if="revision.revision.transaction_type === 'update'">
            <span class="fa-stack" v-if="revision.data.state === 'active' && !revision.diff.state">
              <i class="fa fa-circle fa-stack-2x text-primary"></i>
              <i class="fa fa-sm fa-pen fa-stack-1x text-white"></i>
            </span>

            <span class="fa-stack" v-if="revision.data.state === 'deleted'">
              <i class="fa fa-circle fa-stack-2x text-danger"></i>
              <i class="fa fa-sm fa-trash fa-stack-1x text-white"></i>
            </span>

            <span class="fa-stack" v-if="revision.data.state === 'active'
                                         && revision.diff.state
                                         && revision.diff.state.prev === 'deleted'">
              <i class="fa fa-circle fa-stack-2x text-info"></i>
              <i class="fa fa-sm fa-trash-restore fa-stack-1x text-white"></i>
            </span>
          </span>
        </slot>

        <slot name="user" v-bind:revision="revision">
          <identity-popover :displayname="revision.revision.user.identity.displayname"
                            :username="revision.revision.user.identity.username"
                            :type="revision.revision.user.identity.identity_name"
                            :url="revision.revision.user._links.view"
                            :image="revision.revision.user._links.image"
                            :timestamp="kadi.utils.timestamp(revision.revision.user.last_modified)">
          </identity-popover>
        </slot>

        <slot name="text" v-bind:revision="revision">
          <span v-if="revision.revision.transaction_type === 'create'">created</span>
          <span v-if="revision.revision.transaction_type === 'update'">
            <span v-if="revision.data.state === 'active' && !revision.diff.state">updated</span>
            <span v-if="revision.data.state === 'deleted'">deleted</span>
            <span v-if="revision.data.state === 'active'
                        && revision.diff.state
                        && revision.diff.state.prev === 'deleted'">
              restored
            </span>
          </span>

          <a :href="revision._links.view">
            <strong>{{ revision.data.title }}</strong>
          </a>
        </slot>

        <small class="text-muted ml-1">
          <from-now :timestamp="revision.revision.timestamp"></from-now>
        </small>
      </p>
    </div>

    <em class="text-muted" v-if="initialized && revisions.length === 0">No revisions.</em>
    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    <dynamic-pagination class="mt-4"
                        :endpoint="endpoint"
                        :args="{_internal: true}"
                        :total="total"
                        :per-page="10"
                        @update-data="updateData"
                        ref="pagination">
    </dynamic-pagination>
  </div>
</template>

<script>
  export default {
    data: function() {
      return {
        revisions: [],
        total: 0,
        initialized:false
      }
    },
    props: {
      endpoint: String
    },
    methods: {
      updateData: function(data) {
        this.initialized = true;
        this.revisions = data.items;
        this.total = data._pagination.total_items;
      }
    },
    mounted: function() {
      this.$refs.pagination.updateData();
    }
  }
</script>
