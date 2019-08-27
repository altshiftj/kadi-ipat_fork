Vue.component('object-links', {
  data: function() {
    return {
      objects: [],
      filteredObjects: [],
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
  methods: {
    removeLink: function(object) {
      kadi.confirm(`Are you sure you want to remove '${object.title}'?`, () => {
        $.ajax({
          url: object._actions.remove_link,
          method: 'DELETE'
        }).done(() => {
          kadi.removeFromList(this.objects, object);
        }).fail(xhr => kadi.alerts.alert('Error removing link.', {xhr: xhr}));
      });
    }
  },
  computed: {
    paginatedObjects: function() {
      return kadi.paginateList(this.filteredObjects, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint).done(data => {
      this.objects = data;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading objects.', {xhr: xhr}));
  },
  template: `
    <div>
      <p>
        <strong>{$ title $}</strong>
        <span class="badge badge-pill badge-light text-muted">{$ objects.length $}</span>
      </p>

      <ul class="list-group mb-3" v-if="objects.length > 0">
        <li class="list-group-item py-1" v-for="object in paginatedObjects">
          <div class="d-flex justify-content-between align-items-center">
            <div>
              <a :href="object._links.view">
                <small>
                  <i class="fa pr-1"
                     :class="{'fa-lock': object.visibility === 'private',
                              'fa-lock-open': object.visibility === 'public'}">
                  </i>
                </small>
                <strong>{$ object.title $}</strong>
                <br>
                <small>@{$ object.identifier $}</small>
              </a>
            </div>
            <button type="button"
                    class="btn btn-sm btn-light"
                    @click="removeLink(object)">
              <i class="fa fa-trash"></i>
            </button>
          </div>
        </li>
      </ul>

      <em class="text-muted" v-if="objects.length === 0 && initialized">{$ placeholder $}</em>

      <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

      <list-control :list="objects"
                    :total="filteredObjects.length"
                    :filter-props="['title', 'identifier']"
                    @update-page="page = $event"
                    @filter-items="filteredObjects = $event">
      </list-control>

    </div>
  `
});
