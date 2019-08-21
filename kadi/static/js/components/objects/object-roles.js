Vue.component('object-roles', {
  data: function() {
    return {
      subjects: [],
      filteredSubjects: [],
      page: 1,
      initialized: false
    }
  },
  props: {
    id: String,
    title: String,
    placeholder: String,
    endpoint: String,
    collapsed: {
      type: Boolean,
      default: true
    },
    perPage: {
      type: Number,
      default: 10
    }
  },
  computed: {
    paginatedSubjects: function() {
      return kadi.paginateList(this.filteredSubjects, this.page, this.perPage);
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
          subject.title = item.user.identity.title;
          subject.identifier = item.user.identity.identifier;
          subject.view = item.user._links.view
        } else {
          subject.title = item.group.title;
          subject.identifier = item.group.identifier;
          subject.view = item.group._links.view
          subject.group = item.group;
        }

        this.subjects.push(subject);
      });
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading roles.', {xhr: xhr, type: 'danger'}));
  },
  template: `
    <div>

      <collapse-item :id="id + '-collapse'" :collapsed="collapsed" @collapse-item="$('#' + $event).collapse('toggle')">
        <strong>{$ title $}</strong>
        <span class="badge badge-pill badge-light text-muted">{$ subjects.length $}</span>
      </collapse-item>

      <div class="collapse mt-2" :id="id + '-collapse'" :class="{'show': !collapsed}">

        <div class="card-columns">
          <div v-for="subject in paginatedSubjects">
            <a :href="subject.view">
              <div class="card mb-3">
                <div class="card-body py-2">

                  <span v-if="subject.group">
                    <img class="img-thumbnail float-right mb-2"
                         width="75"
                         v-if="subject.group._links.image"
                         :src="subject.group._links.image">

                    <small>
                      <i class="fa pr-1" :class="{'fa-lock': subject.group.visibility === 'private',
                                                  'fa-lock-open': subject.group.visibility === 'public'}">
                      </i>
                    </small>
                  </span>

                  <strong>{$ subject.title $}</strong>
                  <br>
                  <small>@{$ subject.identifier $}</small>
                  <br>
                  <small class="text-muted">{$ kadi.capitalize(subject.role) $}</small>
                </div>
              </div>
            </a>
          </div>
        </div>

        <em class="text-muted" v-if="filteredSubjects.length === 0 && initialized">{$ placeholder $}</em>

        <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

        <list-control :list="subjects"
                      :total="filteredSubjects.length"
                      :filter-props="['title', 'identifier', 'role']"
                      :per-page="perPage"
                      @update-page="page = $event"
                      @filter-items="filteredSubjects = $event">
        </list-control>

      </div>

    </div>
  `
});
