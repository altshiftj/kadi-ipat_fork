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
    <div v-if="initialized">
      <div class="row">
        <span class="col-sm-2">User</span>
        <div :class="{'col-sm-8': revision._links.view_object, 'col-sm-10': !revision._links.view_object}">
          <identity-popover :displayname="revision.revision.user.identity.displayname"
                            :username="revision.revision.user.identity.username"
                            :type="revision.revision.user.identity.identity_name"
                            :url="revision.revision.user._links.view"
                            :image="revision.revision.user._links.image"
                            :timestamp="kadi.utils.timestamp(revision.revision.user.last_modified)">
          </identity-popover>
        </div>
        <div class="col-sm-2 d-sm-flex justify-content-end" v-if="revision._links.view_object">
          <a class="btn btn-sm btn-light" :href="revision._links.view_object">View object</a>
        </div>
      </div>

      <div class="row mt-2">
        <span class="col-sm-2">Object ID</span>
        <span class="col-sm-10">{{ revision.object_id }}</span>
      </div>

      <div class="row mt-2">
        <span class="col-sm-2">Transaction type</span>
        <span class="col-sm-10">{{ revision.revision.transaction_type }}</span>
      </div>

      <div class="row mt-2">
        <span class="col-sm-2">Timestamp</span>

        <div class="col-sm-10">
          <local-timestamp :timestamp="revision.revision.timestamp"></local-timestamp>
          <br>
          <small class="text-muted">
            (<from-now :timestamp="revision.revision.timestamp"></from-now>)
          </small>
        </div>
      </div>

      <hr>

      <div v-for="(value, prop) in revision.data">
        <div class="row" >
          <span class="col-sm-2">{{ kadi.utils.capitalize(prop) }}</span>

          <div class="col-sm-10 diff-delete" v-if="revision.diff[prop]">
            <pre class="ws mono crossed inline"
                 v-if="revision.diff[prop]['prev']">{{ revision.diff[prop]['prev'] }}</pre>
            <pre class="ws mono inline crossed text-muted" v-if="!revision.diff[prop]['prev']">null</pre>
          </div>

          <div class="col-sm-10" v-if="!revision.diff[prop]">
            <pre class="ws mono inline">{{ value }}</pre>
          </div>
        </div>

        <div class="row" v-if="revision.diff[prop]">
          <span class="col-sm-2">&nbsp;</span>
          <div class="col-sm-10 diff-add">
            <pre class="ws mono inline">{{ revision.diff[prop]['new'] }}</pre>
          </div>
        </div>

        <br>
      </div>
    </div>

    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      revision: null,
      initialized: false,
    }
  },
  props: {
    endpoint: String
  },
  mounted: function() {
    $.ajax(this.endpoint)
    .done(data => {
      this.revision = data;
      this.initialized = true;
    })
    .fail(xhr => kadi.alert('Error loading revision.', {xhr}));
  }
};
</script>
