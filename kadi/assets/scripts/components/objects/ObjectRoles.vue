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
    <p>
      <strong>{{ title }}</strong>
      <span class="badge badge-pill badge-light text-muted">{{ subjects.length }}</span>
    </p>

    <div class="card-columns">
      <div v-for="subject in paginatedSubjects">
        <a :href="subject.view">
          <div class="card mb-3">
            <div class="card-body py-2">
              <span v-if="subject.group">
                <img class="img-thumbnail float-right mb-2"
                     width="75"
                     v-if="subject.group._links.image"
                     :src="subject.group._links.image + '?ts=' + kadi.utils.timestamp(subject.group.last_modified)">

                <small>
                  <i class="fa mr-1" :class="{'fa-lock': subject.group.visibility === 'private',
                                              'fa-lock-open': subject.group.visibility === 'public'}">
                  </i>
                </small>
              </span>

              <strong>{{ subject.title }}</strong>
              <br>
              <small>@{{ subject.identifier }}</small>
              <small class="text-muted" v-if="subject.user">
                ({{ subject.user.identity.identity_name }} account)
              </small>
              <br>
              <small>Role: {{ kadi.utils.capitalize(subject.role) }}</small>
            </div>
          </div>
        </a>
      </div>
    </div>

    <em class="text-muted" v-if="filteredSubjects.length === 0 && initialized">{{ placeholder }}</em>
    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    <list-control :list="subjects"
                  :total="filteredSubjects.length"
                  :filter-props="['title', 'identifier', 'role']"
                  :per-page="perPage"
                  @update-page="page = $event"
                  @filter-items="filteredSubjects = $event">
    </list-control>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      subjects: [],
      filteredSubjects: [],
      page: 1,
      initialized: false
    }
  },
  props: {
    title: String,
    placeholder: String,
    endpoint: String,
    perPage: {
      type: Number,
      default: 10
    }
  },
  computed: {
    paginatedSubjects: function() {
      return kadi.utils.paginateList(this.filteredSubjects, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint)
    .done(data => {
      data.forEach(item => {
        let subject = {
          role: item.role.name
        };

        if (item.user) {
          subject.title = item.user.identity.displayname;
          subject.identifier = item.user.identity.username;
          subject.view = item.user._links.view
          subject.user = item.user;
        } else {
          subject.title = item.group.title;
          subject.identifier = item.group.identifier;
          subject.view = item.group._links.view
          subject.group = item.group;
        }

        this.subjects.push(subject);
      });
      this.initialized = true;
    }).fail(xhr => kadi.alert('Error loading roles.', {xhr}));
  }
};
</script>
