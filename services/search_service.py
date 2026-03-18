"""
Search service for querying cemetery data.

Responsibility: Search and filter layer data.
Single Responsibility: Only handles search logic, not UI or data access.
"""

from typing import List, Tuple, Optional, Any

from core.repository import get_feature_value


class SearchService:
    """
    Service for searching and filtering cemetery data.
    
    Responsibilities:
    - Execute search queries on layers
    - Format search results for display
    - Filter by date range
    
    Single Reason to Change: Search behavior requirements change.
    """
    
    SEARCH_FIELD_MAP = {
        'Burials': {
            'name_fields': ['FirstName', 'LastName'],
            'date_field': 'DateBuried',
            'display_fields': ['FirstName', 'LastName', 'DateBuried', 'GravesiteID']
        },
        'Owners': {
            'name_fields': ['FirstName', 'LastName'],
            'date_field': 'PurchaseDate',
            'display_fields': ['FirstName', 'LastName', 'PurchaseDate', 'Address']
        },
        'Gravesites': {
            'name_fields': ['GravesiteNumber'],
            'date_field': None,
            'display_fields': ['GravesiteNumber', 'Status', 'LotID']
        }
    }
    
    def search(
        self,
        layer: Any,
        search_type: str,
        search_text: str,
        date_from: Optional[str] = None,
        date_from_str: str = '',
        date_to_str: str = ''
    ) -> Tuple[List[Any], List[str]]:
        """
        Perform search on layer.
        
        Args:
            layer: QGIS vector layer to search
            search_type: Type of entity to search (Burials, Owners, Gravesites)
            search_text: Text to search for
            date_from: Deprecated, use date_from_str
            date_from_str: Start date for filter
            date_to_str: End date for filter
        
        Returns:
            Tuple of (matching_features, display_field_names)
        """
        if not layer:
            return [], []
        
        config = self.SEARCH_FIELD_MAP.get(search_type, {})
        name_fields = self._get_valid_fields(layer, config.get('name_fields', []))
        date_field = config.get('date_field') if self._field_exists(layer, config.get('date_field')) else None
        
        if not name_fields:
            name_fields = [f.name() for f in layer.fields()][:2]
        
        results = self._filter_features(
            layer, name_fields, date_field,
            search_text, date_from_str, date_to_str
        )
        
        return results, config.get('display_fields', [])
    
    def format_result(
        self,
        feature: Any,
        display_fields: List[str],
        search_type: str
    ) -> dict:
        """
        Format feature for display.
        
        Args:
            feature: QGIS feature to format
            display_fields: Fields to include in display
            search_type: Type of entity
        
        Returns:
            Dictionary with name, date, location, id keys
        """
        if search_type == 'Burials':
            first = get_feature_value(feature, 'FirstName', '')
            last = get_feature_value(feature, 'LastName', '')
            name = f"{first} {last}".strip() or ''
            date = str(get_feature_value(feature, 'DateBuried', ''))
            location = str(get_feature_value(feature, 'GravesiteID', ''))
        elif search_type == 'Owners':
            first = get_feature_value(feature, 'FirstName', '')
            last = get_feature_value(feature, 'LastName', '')
            name = f"{first} {last}".strip() or ''
            date = str(get_feature_value(feature, 'PurchaseDate', ''))
            location = str(get_feature_value(feature, 'Address', ''))
        else:
            name = str(get_feature_value(feature, 'GravesiteNumber', ''))
            date = str(get_feature_value(feature, 'Status', ''))
            location = str(get_feature_value(feature, 'LotID', ''))
        
        return {
            'name': name,
            'date': date,
            'location': location,
            'id': feature.id()
        }
    
    def _filter_features(
        self,
        layer: Any,
        name_fields: List[str],
        date_field: Optional[str],
        search_text: str,
        date_from: str,
        date_to: str
    ) -> List[Any]:
        """Filter features by search criteria."""
        features = []
        
        if search_text:
            features = self._search_by_text(layer, name_fields, search_text)
        else:
            features = list(layer.getFeatures())
        
        if date_field and (date_from or date_to):
            features = self._filter_by_date(features, date_field, date_from, date_to)
        
        return features
    
    def _search_by_text(
        self,
        layer: Any,
        name_fields: List[str],
        search_text: str
    ) -> List[Any]:
        """Search features by text in name fields."""
        results = []
        search_lower = search_text.lower()
        
        for feature in layer.getFeatures():
            for field in name_fields:
                value = get_feature_value(feature, field)
                if value and search_lower in str(value).lower():
                    results.append(feature)
                    break
        
        return results
    
    def _filter_by_date(
        self,
        features: List[Any],
        date_field: str,
        date_from: str,
        date_to: str
    ) -> List[Any]:
        """Filter features by date range."""
        filtered = []
        
        for feature in features:
            date_val = get_feature_value(feature, date_field)
            if not date_val:
                filtered.append(feature)
                continue
            
            date_str = str(date_val)
            passes = True
            
            if date_from and date_to:
                passes = date_from <= date_str <= date_to
            elif date_from:
                passes = date_from <= date_str
            elif date_to:
                passes = date_str <= date_to
            
            if passes:
                filtered.append(feature)
        
        return filtered
    
    def _get_valid_fields(
        self,
        layer: Any,
        preferred_fields: List[str]
    ) -> List[str]:
        """Get valid fields from preferred list."""
        return [f for f in preferred_fields if self._field_exists(layer, f)]
    
    def _field_exists(self, layer: Any, field_name: str) -> bool:
        """Check if field exists in layer."""
        if not field_name:
            return False
        return field_name in [f.name() for f in layer.fields()]