Vue.component('object-permissions', {
  data: function() {
    return {
      subjects: [],
      filteredSubjects: [],
      filterProps: ['title', 'identifier', 'role'],
      subjectsPage: 1,
      initialized_: false
    }
  },
  props: {
    id: String,
    title: String,
    placeholder: String,
    dataEndpoint: String,
    roles: Array,
    collapsed: {
      type: Boolean,
      default: false
    },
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
        data: JSON.stringify({user: {id: subject.id}, role: {name: subject.role}})
      })
      .fail(xhr => this.$emit('error', 'Error changing permission.', xhr))
      .always(() => subject.updating = false);
    },
    removeRole: function(subject) {
      $.ajax({
        url: subject.removeEndpoint,
        method: 'DELETE'
      })
      .done(() => kadi.removeFromList(this.subjects, subject))
      .fail(xhr => this.$emit('error', 'Error removing permission.', xhr));
    }
  },
  computed: {
    paginatedSubjects: function() {
      return kadi.paginateList(this.filteredSubjects, this.subjectsPage, this.perPage);
    },
    initialized: function() {
      return this.roles.length > 0 && this.initialized_;
    }
  },
  mounted: function() {
    $.ajax(this.dataEndpoint)
    .done(data => {
      data.forEach(item => {
        let subject = {
          role: item.role.name,
          removeEndpoint: item._actions.remove_role || item._actions.remove_member,
          changeEndpoint: item._actions.change_role || item._actions.change_member,
          updating: false
        };
        if (item.user) {
          const identity = item.user.identity;
          subject.id = item.user.id;
          subject.title = identity.title;
          subject.identifier = identity.identifier;
          subject.identityType = identity.identity_name;
          subject.viewEndpoint = item.user._links.view;

          this.filterProps.push('identityType');
        } else {
          subject.id = item.group.id;
          subject.title = item.group.title;
          subject.identifier = item.group.identifier;
          subject.identityType = null;
          subject.viewEndpoint = item.group._links.view;
        }
        this.subjects.push(subject);
      });
      this.initialized_ = true;
    }).fail(xhr => this.$emit('error', 'Error loading permissions.', xhr));
  },
  template: `
    <div>

      <collapse-item :id="id + '-collapse'" :collapsed="collapsed" @collapse-item="$('#' + $event).collapse('toggle')">
        <strong>{$ title $}</strong>
        <span class="badge badge-pill badge-light text-muted">{$ subjects.length $}</span>
      </collapse-item>

      <div class="collapse mt-2" :id="id + '-collapse'" :class="{'show': !collapsed}">

        <ul class="list-group mb-3" v-if="paginatedSubjects.length > 0">
          <li class="list-group-item py-1" v-for="subject in paginatedSubjects">
            <div class="row align-items-center">

              <div class="col-lg-8">
                <a :href="subject.viewEndpoint" target="_blank">
                  <strong>{$ subject.title $}</strong>
                  @{$ subject.identifier $}
                </a>
                <small v-if="subject.identityType">({$ subject.identityType $})</small>
              </div>

              <div class="col-lg-3">
                <select class="custom-select custom-select-sm role-select"
                        v-model="subject.role"
                        :disabled="subject.updating"
                        @change="changeRole(subject)">
                    <option v-for="role in roles" :value="role.name">{$ kadi.capitalize(role.name) $}</option>
                </select>
              </div>

              <div class="col-lg-1 d-flex justify-content-end">
                <button type="button"
                        class="btn btn-sm btn-light"
                        @click="kadi.confirm(\`Are you sure you want to remove '\${subject.title}'?\`, removeRole,
                                             subject)">
                  <i class="fa fa-trash"></i>
                </button>
              </div>

            </div>
          </li>
        </ul>

        <em class="text-muted" v-if="subjects.length === 0 && initialized">{$ placeholder $}</em>

        <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

        <list-control :list="subjects"
                      :paginated-list="filteredSubjects"
                      :filter-props="filterProps"
                      @update-page="subjectsPage = $event"
                      @filter-items="filteredSubjects = $event">
        </list-control>

      </div>

    </div>
  `
});
