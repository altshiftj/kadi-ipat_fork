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

    <ul class="list-group mb-3" v-if="paginatedSubjects.length > 0">
      <li class="list-group-item py-1" v-for="subject in paginatedSubjects">
        <div class="row align-items-center">
          <div class="col-md-8" v-if="subject.user">
            <identity-popover :displayname="subject.user.identity.displayname"
                              :username="subject.user.identity.username"
                              :type="subject.user.identity.identity_name"
                              :url="subject.user._links.view"
                              :image="subject.user._links.image"
                              :timestamp="kadi.utils.timestamp(subject.user.last_modified)">
            </identity-popover>
          </div>

          <div class="col-md-8" v-if="subject.group">
            <a :href="subject.group._links.view">
              <small>
                <i class="fa mr-1" :class="{'fa-lock': subject.group.visibility === 'private',
                                            'fa-lock-open': subject.group.visibility === 'public'}">
                </i>
              </small>
              <strong>{{ subject.title }}</strong>
              <br>
              <small>@{{ subject.identifier }}</small>
            </a>
          </div>

          <div class="col-md-3">
            <select class="custom-select custom-select-sm role-select"
                    v-model="subject.role"
                    :disabled="subject.updating"
                    @change="changeRole(subject)">

                <option v-for="role in roles" :value="role.name">{{ kadi.utils.capitalize(role.name) }}</option>
            </select>
          </div>

          <div class="col-md-1 d-md-flex justify-content-end">
            <button type="button" class="btn btn-sm btn-light" @click="removeRole(subject)">
              <i class="fa fa-trash"></i>
            </button>
          </div>
        </div>
      </li>
    </ul>

    <em class="text-muted" v-if="subjects.length === 0 && initialized">{{ placeholder }}</em>
    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    <list-control :list="subjects"
                  :total="filteredSubjects.length"
                  :filter-props="['title', 'identifier', 'role']"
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
      initialized_: false
    }
  },
  props: {
    title: String,
    placeholder: String,
    endpoint: String,
    roles: Array,
    perPage: {
      type: Number,
      default: 10
    }
  },
  methods: {
    changeRole: function(subject) {
      subject.updating = true;
      $.ajax({
        url: subject.changeEndpoint,
        method: 'PATCH',
        data: JSON.stringify({role: {name: subject.role}})
      })
      .fail(xhr => kadi.alert('Error changing role.', {xhr}))
      .always(() => subject.updating = false);
    },
    removeRole: function(subject) {
      if (!confirm(`Are you sure you want to remove '${subject.title}'?`)) {
        return;
      }

      $.ajax({
        url: subject.removeEndpoint,
        method: 'DELETE'
      })
      .done(() => kadi.utils.removeFromList(this.subjects, subject))
      .fail(xhr => kadi.alert('Error removing role.', {xhr}));
    }
  },
  computed: {
    paginatedSubjects: function() {
      return kadi.utils.paginateList(this.filteredSubjects, this.page, this.perPage);
    },
    initialized: function() {
      return this.roles.length > 0 && this.initialized_;
    }
  },
  mounted: function() {
    $.ajax(this.endpoint)
    .done(data => {
      data.forEach(item => {
        let subject = {
          role: item.role.name,
          removeEndpoint: item._actions.remove_role || item._actions.remove_member,
          changeEndpoint: item._actions.change_role || item._actions.change_member,
          updating: false
        };

        if (item.user) {
          subject.title = item.user.identity.displayname;
          subject.identifier = item.user.identity.username;
          subject.user = item.user;
        } else {
          subject.title = item.group.title;
          subject.identifier = item.group.identifier;
          subject.group = item.group;
        }

        this.subjects.push(subject);
      });
      this.initialized_ = true;
    }).fail(xhr => kadi.alert('Error loading permissions.', {xhr}));
  }
};
</script>
