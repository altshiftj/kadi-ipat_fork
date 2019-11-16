<template>
  <div>
    <p>
      <strong>{{ title }}</strong>
      <span class="badge badge-pill badge-light text-muted">{{ subjects.length }}</span>
    </p>

    <ul class="list-group mb-3" v-if="paginatedSubjects.length > 0">
      <li class="list-group-item py-1" v-for="subject in paginatedSubjects">
        <div class="row align-items-center">
          <div class="col-lg-8" v-if="subject.user">
            <identity-popover :title="subject.title"
                              :identifier="subject.identifier"
                              :type="subject.user.identity.identity_name"
                              :url="subject.user._links.view"
                              :image="subject.user._links.image"
                              :timestamp="kadi.utils.timestamp(subject.user.last_modified)">
            </identity-popover>
          </div>

          <div class="col-lg-8" v-if="subject.group">
            <a :href="subject.group._links.view">
              <small>
                <i class="fa pr-1" :class="{'fa-lock': subject.group.visibility === 'private',
                                            'fa-lock-open': subject.group.visibility === 'public'}">
                </i>
              </small>
              <strong>{{ subject.title }}</strong>
              <br>
              <small>@{{ subject.identifier }}</small>
            </a>
          </div>

          <div class="col-lg-3">
            <select class="custom-select custom-select-sm role-select"
                    v-model="subject.role"
                    :disabled="subject.updating"
                    @change="changeRole(subject)">

                <option v-for="role in roles" :value="role.name">{{ kadi.utils.capitalize(role.name) }}</option>
            </select>
          </div>

          <div class="col-lg-1 d-flex justify-content-end">
            <button type="button"
                    class="btn btn-sm btn-light"
                    @click="removeRole(subject)">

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
      .fail(xhr => kadi.alerts.alert('Error changing role.', {xhr: xhr}))
      .always(() => subject.updating = false);
    },
    removeRole: function(subject) {
      kadi.utils.confirm(`Are you sure you want to remove '${subject.title}'?`, () => {
        $.ajax({
          url: subject.removeEndpoint,
          method: 'DELETE'
        })
        .done(() => kadi.utils.removeFromList(this.subjects, subject))
        .fail(xhr => kadi.alerts.alert('Error removing role.', {xhr: xhr}));
      });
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
          subject.id = item.user.id;
          subject.title = item.user.identity.title;
          subject.identifier = item.user.identity.identifier;
          subject.user = item.user;
        } else {
          subject.id = item.group.id;
          subject.title = item.group.title;
          subject.identifier = item.group.identifier;
          subject.group = item.group;
        }

        this.subjects.push(subject);
      });
      this.initialized_ = true;
    }).fail(xhr => kadi.alerts.alert('Error loading permissions.', {xhr: xhr}));
  }
};
</script>
